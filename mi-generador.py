import sys

TEMPLATE_SERVER = """name: tp0
services:
  server:
    container_name: server
    image: server:latest
    entrypoint: python3 /main.py
    environment:
      - PYTHONUNBUFFERED=1
      - CLIENT_AMOUNT={cantidad_clientes}
    networks:
      - testing_net
    volumes:
      - type: bind
        source: ./server/config.ini
        target: /config.ini

"""

TEMPLATE_CLIENT = """  client{n}:
    container_name: client{n}
    image: client:latest
    entrypoint: /client
    environment:
      - CLI_ID={n}
    networks:
      - testing_net
    depends_on:
      - server
    volumes:
      - type: bind
        source: ./client/config.yaml
        target: /config.yaml
      - type: bind
        source: ./.data/agency-{n}.csv
        target: /data/agency-{n}.csv
        read_only: true

"""

TEMPLATE_NETWORK = """networks:
  testing_net:
  
"""


def main():
    archivo_salida = sys.argv[1]
    cantidad_clientes = int(sys.argv[2])

    contenido = TEMPLATE_SERVER.format(cantidad_clientes=cantidad_clientes)

    for i in range(1, cantidad_clientes + 1):
        contenido += TEMPLATE_CLIENT.format(n=i)

    contenido += TEMPLATE_NETWORK

    with open(archivo_salida, "w") as f:
        f.write(contenido)


if __name__ == "__main__":
    main()