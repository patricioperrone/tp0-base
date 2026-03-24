package common

import (
	"encoding/json"
	"os"
)

type Apuesta struct {
	Agencia    string `json:"agencia"`
	Nombre     string `json:"nombre"`
	Apellido   string `json:"apellido"`
	Documento  string `json:"documento"`
	Nacimiento string `json:"nacimiento"`
	Numero     string `json:"numero"`
}

func ConstruirApuestaDesdeEntorno(idAgencia string) Apuesta {
	return Apuesta{
		Agencia:    idAgencia,
		Nombre:     os.Getenv("NOMBRE"),
		Apellido:   os.Getenv("APELLIDO"),
		Documento:  os.Getenv("DOCUMENTO"),
		Nacimiento: os.Getenv("NACIMIENTO"),
		Numero:     os.Getenv("NUMERO"),
	}
}

func SerializarApuesta(apuesta Apuesta) (string, error) {
	datos, err := json.Marshal(apuesta)
	if err != nil {
		return "", err
	}

	return string(datos), nil
}