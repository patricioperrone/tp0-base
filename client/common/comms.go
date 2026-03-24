package common

import (
	"fmt"
	"io"
	"net"
	"strconv"
)

const LargoHeader = 4

func enviarExactamente(conn net.Conn, contenido []byte) error {
	enviados := 0

	for enviados < len(contenido) {
		n, err := conn.Write(contenido[enviados:])
		if err != nil {
			return err
		}
		if n == 0 {
			return fmt.Errorf("el servidor cerro la conexion antes de completar el envio")
		}
		enviados += n
	}

	return nil
}

func leerExactamente(conn net.Conn, largo int) ([]byte, error) {
	contenido := make([]byte, largo)
	recibidos := 0

	for recibidos < largo {
		n, err := conn.Read(contenido[recibidos:])
		if err != nil {
			if err == io.EOF {
				return nil, fmt.Errorf("el servidor cerró la conexion antes de completar el mensaje")
			}
			return nil, err
		}
		if n == 0 {
			return nil, fmt.Errorf("el servdor cerro la conexion antes de completar el mensaje")
		}
		recibidos += n
	}

	return contenido, nil
}

func enviarMensaje(conn net.Conn, mensaje string) error {
	payload := []byte(mensaje)
	header := fmt.Sprintf("%0*d", LargoHeader, len(payload))

	if len(header) != LargoHeader {
		return fmt.Errorf("el payload excede el largo maximo soportado por el header")
	}

	if err := enviarExactamente(conn, []byte(header)); err != nil {
		return err
	}

	if err := enviarExactamente(conn, payload); err != nil {
		return err
	}

	return nil
}

func recibirMensaje(conn net.Conn) (string, error) {
	header, err := leerExactamente(conn, LargoHeader)
	if err != nil {
		return "", err
	}

	largoContenido, err := strconv.Atoi(string(header))
	if err != nil {
		return "", fmt.Errorf("no fue posible convertir el largo del mensaje a entero")
	}

	if largoContenido < 0 {
		return "", fmt.Errorf("el largo del mensaje no puede ser negativo")
	}

	contenido, err := leerExactamente(conn, largoContenido)
	if err != nil {
		return "", err
	}

	return string(contenido), nil
}