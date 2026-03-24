import socket
import logging
import signal

from common.comms import recibir_mensaje, enviar_mensaje
from common.utils import deserializar_apuesta, store_bets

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
        # Initialize server socket
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.settimeout(1.0)
        self._server_socket.bind(('', port))
        self._server_socket.listen(listen_backlog)

        # Miro el socket desde una variable global para cerrarlo en SIGTERM
        global server_sock
        server_sock = self._server_socket

    def run(self):
        """
        Dummy Server loop

        Server that accept a new connections and establishes a
        communication with a client. After client with communucation
        finishes, servers starts to accept new connections again
        """

        # Registrar el Handler de SIGTERM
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
        """
        Read message from a specific client socket and closes the socket

        If a problem arises in the communication with the client, the
        client socket will also be closed
        """
        try:
            # Pongo time-out por si un cliente no respeta el protocolo.
            client_sock.settimeout(3)

            # Recibo el mensaje con el protocolo:
            # Primero envia tamanio del mensaje en 4 bytes, luego mensaje.
            msg = recibir_mensaje(client_sock)
            addr = client_sock.getpeername()

            logging.info(
                f'action: receive_message | result: success | ip: {addr[0]} | msg: {msg}'
            )

            # Levanto el JSON y lo convierto a Bet
            apuesta = deserializar_apuesta(msg)

            # Guardo
            store_bets([apuesta])

            logging.info(
                f'action: apuesta_almacenada | result: success | dni: {apuesta.document} | numero: {apuesta.number}'
            )

            # Confirmo al cliente que la apuesta fue recibida y almacenada.
            respuesta = 'OK'
            enviar_mensaje(client_sock, respuesta)

            logging.info(
                f'action: send_message | result: success | ip: {addr[0]} | msg: {respuesta}'
            )

        except socket.timeout:
            logging.error('action: receive_message | result: fail | error: timeout')
        except ConnectionError as e:
            logging.error(f'action: receive_message | result: fail | error: {e}')
        except ValueError as e:
            logging.error(f'action: receive_message | result: fail | error: {e}')
        except OSError as e:
            logging.error(f'action: receive_message | result: fail | error: {e}')
        finally:
            try:
                client_sock.close()
            except OSError:
                pass

    def __accept_new_connection(self):
        """
        Accept new connections

        Function blocks until a connection to a client is made.
        Then connection created is printed and returned
        """

        # Connection arrived
        logging.info('action: accept_connections | result: in_progress')
        c, addr = self._server_socket.accept()
        logging.info(f'action: accept_connections | result: success | ip: {addr[0]}')
        return c