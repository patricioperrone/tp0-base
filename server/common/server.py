import json
import socket
import logging
import signal

from common.comms import recibir_mensaje, enviar_mensaje
from common.utils import deserializar_apuesta, store_bets, deserializar_batch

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
    def __init__(self, port, listen_backlog):
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.settimeout(1.0)
        self._server_socket.bind(('', port))
        self._server_socket.listen(listen_backlog)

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
        try:
            client_sock.settimeout(3)

            msg = recibir_mensaje(client_sock)
            addr = client_sock.getpeername()

            logging.info(
                f'action: receive_message | result: success | ip: {addr[0]} | msg: {msg}'
            )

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

        except socket.timeout:
            logging.error('action: receive_message | result: fail | error: timeout')
            try:
                enviar_mensaje(client_sock, 'ERROR')
            except Exception:
                pass
        except (ConnectionError, ValueError, OSError) as e:
            cantidad = self.__cantidad_apuestas(msg if 'msg' in locals() else None)
            if cantidad is not None:
                logging.error(f'action: apuesta_recibida | result: fail | cantidad: {cantidad}')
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