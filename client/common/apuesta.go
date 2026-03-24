package common

import (
	"encoding/csv"
	"encoding/json"
	"fmt"
	"os"
	"strings"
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

func SerializarBatch(apuestas []Apuesta) (string, error) {
	datos, err := json.Marshal(apuestas)
	if err != nil {
		return "", err
	}
	return string(datos), nil
}

func LeerApuestasDesdeCSV(path string, idAgencia string) ([]Apuesta, error) {
	archivo, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("no se pudo abrir el CSV: %w", err)
	}
	defer archivo.Close()

	reader := csv.NewReader(archivo)
	reader.TrimLeadingSpace = true

	records, err := reader.ReadAll()
	if err != nil {
		return nil, fmt.Errorf("no se pudo leer el CSV: %w", err)
	}

	apuestas := make([]Apuesta, 0, len(records))

	for i, record := range records {
		// salteo filas vacías
		if len(record) == 0 {
			continue
		}

		// asumo formato fijo sin header:
		// nombre,apellido,documento,nacimiento,numero
		if len(record) < 5 {
			return nil, fmt.Errorf("fila %d inválida: se esperaban 5 columnas", i+1)
		}

		apuesta := Apuesta{
			Agencia:    idAgencia,
			Nombre:     strings.TrimSpace(record[0]),
			Apellido:   strings.TrimSpace(record[1]),
			Documento:  strings.TrimSpace(record[2]),
			Nacimiento: strings.TrimSpace(record[3]),
			Numero:     strings.TrimSpace(record[4]),
		}

		if apuesta.Nombre == "" || apuesta.Apellido == "" || apuesta.Documento == "" ||
			apuesta.Nacimiento == "" || apuesta.Numero == "" {
			return nil, fmt.Errorf("fila %d inválida: hay campos vacíos", i+1)
		}

		apuestas = append(apuestas, apuesta)
	}

	if len(apuestas) == 0 {
		return nil, fmt.Errorf("no se encontraron apuestas en el CSV")
	}

	return apuestas, nil
}