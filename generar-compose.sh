#!/bin/bash

if [ $# -ne 2 ]; then
  echo "Uso: ./generar-compose.sh <archivo_salida> <cantidad_clientes>"
  exit 1
fi

ARCHIVO_SALIDA="$1"
CANT_CLIENTES="$2"

python3 mi-generador.py "$ARCHIVO_SALIDA" "$CANT_CLIENTES"