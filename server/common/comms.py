LARGO_HEADER = 4

def leer_exactamente(socket, largo):
    recibido = 0
    contenido = b''

    while recibido < largo:
        msj = socket.recv(largo - recibido)
        if len(msj) == 0:
            raise ConnectionError('El peer cerro la conexion antes de completar el mensaje')
        else:
            recibido += len(msj)
            contenido += msj
    return contenido

def decode_to_utf(header: str) -> bytes:
    return header.decode("utf-8")

def encode_to_utf(texto: str) -> bytes:
    return texto.encode("utf-8")

def recibir_mensaje(socket):
    # Leo primero el largo del payload, reservados 4 bytes por el protocolo.
    try:
        largo_contenido = int(decode_to_utf(leer_exactamente(socket, LARGO_HEADER)))
    except ValueError:
        raise ValueError("No fue posible convertir el largo de msj a integer")
    if largo_contenido < 0:
        raise ValueError('El largo del mensaje no puede ser negativo')
    # Luego leo el contenido usando ese tamaño.
    contenido = decode_to_utf(leer_exactamente(socket, largo_contenido))
    return contenido

def enviar_exactamente(socket, contenido: bytes):
    enviados = 0

    while enviados < len(contenido):
        n = socket.send(contenido[enviados:])
        if n == 0:
            raise ConnectionError('El peer cerro la conexion antes de completar el envio')
        enviados += n

def enviar_mensaje(socket, mensaje: str):
    payload = encode_to_utf(mensaje)
    header = f"{len(payload):0{LARGO_HEADER}d}".encode("utf-8")

    enviar_exactamente(socket, header)
    enviar_exactamente(socket, payload)