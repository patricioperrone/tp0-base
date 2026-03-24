import os
import json
import socket
import logging
import signal

from common.comms import recibir_mensaje, enviar_mensaje
from common.utils import (
    store_bets,
    deserializar_batch,
    load_bets,
    has_won,
)

shutdown_requested = False
server_sock = None


def signal_handler(sig, frame):
    logging.info('action: shutdown_requested | result: success')
    global shutdown_requested, server_sock
    shutdown_requested = True
    if server_sock is not None:
        try:
            server_sock.close()
        except OSError:
            pass


class Server:
    def __init__(self, port, listen_backlog, agencies_expected):
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.settimeout(1.0)
        self._server_socket.bind(('', port))
        self._server_socket.listen(listen_backlog)
        # Agrego para que le server conozca la cantidad de clientes
        self._agencies_expected = agencies_expected
        self._finished_agencies = set()
        self._draw_done = False
        self._winners_by_agency = {}

        global server_sock
        server_sock = self._server_socket

    def run(self):
        signal.signal(signal.SIGTERM, signal_handler)

        try:
            while not shutdown_requested:
                try:
                    client_sock = self.__accept_new_connection()
                    self.__handle_client_connection(client_sock)
                except socket.timeout:
                    continue
                except OSError:
                    if shutdown_requested:
                        break
                    raise
        finally:
            if self._server_socket is not None:
                try:
                    self._server_socket.close()
                except OSError:
                    pass

    def __handle_client_connection(self, client_sock):
        msg = None
        try:
            client_sock.settimeout(3)

            msg = recibir_mensaje(client_sock)
            addr = client_sock.getpeername()

            logging.info(
                f'action: receive_message | result: success | ip: {addr[0]} | msg: {msg}'
            )

            if msg.startswith('FIN:'):
                self.__handle_finish_message(client_sock, addr, msg)
            elif msg.startswith('WINNERS:'):
                self.__handle_winners_query(client_sock, addr, msg)
            else:
                self.__handle_batch_message(client_sock, addr, msg)

        except socket.timeout:
            logging.error('action: receive_message | result: fail | error: timeout')
            try:
                enviar_mensaje(client_sock, 'ERROR')
            except Exception:
                pass
        except (ConnectionError, ValueError, OSError) as e:
            cantidad = self.__cantidad_apuestas(msg)
            if cantidad is not None:
                logging.error(
                    f'action: apuesta_recibida | result: fail | cantidad: {cantidad}'
                )
            logging.error(f'action: receive_message | result: fail | error: {e}')
            try:
                enviar_mensaje(client_sock, 'ERROR')
            except Exception:
                pass
        finally:
            try:
                client_sock.close()
            except OSError:
                pass

    def __handle_batch_message(self, client_sock, addr, msg):
        apuestas = deserializar_batch(msg)
        cantidad = len(apuestas)

        store_bets(apuestas)

        logging.info(
            f'action: apuesta_recibida | result: success | cantidad: {cantidad}'
        )

        respuesta = 'OK'
        enviar_mensaje(client_sock, respuesta)

        logging.info(
            f'action: send_message | result: success | ip: {addr[0]} | msg: {respuesta}'
        )

    def __handle_finish_message(self, client_sock, addr, msg):
        agency = self.__parse_agency_control_message(msg, 'FIN')

        self._finished_agencies.add(agency)

        # El servidor espra a una cantidad de agnecias que recibio por parametro
        if not self._draw_done and len(self._finished_agencies) == self._agencies_expected:
            self.__run_draw()
            logging.info('action: sorteo | result: success')

        respuesta = 'OK'
        enviar_mensaje(client_sock, respuesta)

        logging.info(
            f'action: send_message | result: success | ip: {addr[0]} | msg: {respuesta}'
        )

    def __handle_winners_query(self, client_sock, addr, msg):
        agency = self.__parse_agency_control_message(msg, 'WINNERS')

        if not self._draw_done:
            respuesta = 'PENDING'
        else:
            winners = self._winners_by_agency.get(agency, [])
            respuesta = json.dumps(winners)

        enviar_mensaje(client_sock, respuesta)

        logging.info(
            f'action: send_message | result: success | ip: {addr[0]} | msg: {respuesta}'
        )

    def __run_draw(self):
        winners_by_agency = {}

        for bet in load_bets():
            if has_won(bet):
                agency = int(bet.agency)
                if agency not in winners_by_agency:
                    winners_by_agency[agency] = []
                winners_by_agency[agency].append(str(bet.document))

        self._winners_by_agency = winners_by_agency
        self._draw_done = True

    def __parse_agency_control_message(self, msg, command):
        prefix = f'{command}:'
        if not msg.startswith(prefix):
            raise ValueError(f'mensaje inválido, se esperaba {prefix}<agencia>')

        agency_str = msg[len(prefix):].strip()
        if agency_str == '':
            raise ValueError('agencia inválida: vacía')

        return int(agency_str)

    def __accept_new_connection(self):
        logging.info('action: accept_connections | result: in_progress')
        c, addr = self._server_socket.accept()
        logging.info(f'action: accept_connections | result: success | ip: {addr[0]}')
        return c

    def __cantidad_apuestas(self, msg):
        if msg is None:
            return None
        try:
            data = json.loads(msg)
            if isinstance(data, list):
                return len(data)
        except Exception:
            pass
        return None