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

func obtenerVariableDeEntorno(nombre string, valorPorDefecto string) string {
	valor := os.Getenv(nombre)
	if valor == "" {
		return valorPorDefecto
	}
	return valor
}

func ConstruirApuestaDesdeEntorno(idAgencia string) Apuesta {
	return Apuesta{
		Agencia:    idAgencia,
		Nombre:     obtenerVariableDeEntorno("NOMBRE", "Santiago Lionel"),
		Apellido:   obtenerVariableDeEntorno("APELLIDO", "Lorca"),
		Documento:  obtenerVariableDeEntorno("DOCUMENTO", "30904465"),
		Nacimiento: obtenerVariableDeEntorno("NACIMIENTO", "1999-03-17"),
		Numero:     obtenerVariableDeEntorno("NUMERO", "7574"),
	}
}

func SerializarApuesta(apuesta Apuesta) (string, error) {
	datos, err := json.Marshal(apuesta)
	if err != nil {
		return "", err
	}

	return string(datos), nil
}