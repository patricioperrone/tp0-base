# TP0 - Sistemas Distribuidos

## Organización de la entrega

La resolución esta  separada en ramas independientes, una por ejercicio, siguiendo el formato pedido por la cátedra:

- `ej1`
- `ej2`
- `ej3`
- `ej4`
- `ej5`
- `ej6`
- `ej7`
- `ej8`

Todas las ramas fueron construidas de manera incremental sobre la anterior

---

## Cómo ejecutar

Para levantar el servidor y los clientes en cada rama:

```bash
make docker-compose-up
```

Para correr los test de la catedra, tambien:

```bash
make test
```

## Parte 2 - Protocolo de comunicación

Para la comunicacon entre cliente y servidor implemente un protocolo simple, sobre TCP.

La idea general fue delimitar bien cada mensaje.

Por eso, cada mensaje se envía en dos partes:

- primero se manda el tamaño del mensaje (lectura de 4 bytes exactos)
- después se manda el payload conociendo el largo

De esta forma, el lado receptor sabe exactamente cuntos bytes leer para reconstruir el mensaje completo, entonces
espero exactamente esa cantidad para continuar, asi evito leer de menso o escribir de menos.

Tambien se pusieron Timeouts, por si hubiera alguna entidad que no respetara el protocolo (como enviar un mensaje mas corto que lo declarado y colgar el sv)

Sobre ese esquema fui agregando las distintas operaciones del TP:

- envío de apuestas
- envío de apuestas por batch
- notificación de fin de carga
- consulta de ganadores

En los ejercicios donde aparece procesamiento por lotes, el cliente agrupa varias apuestas y las manda juntas en un único payload.

Por como habia diseñado el protocolo, esto trajo algunos cambios pero no tuve que reconstruir todo nuevamente, ya que podia seguir enviando
el tamaño del batch usando 4 bytes y luego el payload que ahora era un batch. 

El limite que puse para apuestas en el batch fue 20, pero entiendo que esto no afecta muchola consigna.

## Parte 3 - Concurrencia

En la última parte modifique el servidor para que pueda aceptar conexiones y procesar mensajes en paralelo, en vez de atender todo de forma secuencial.

El punto delicado acá no fue solamente crear concurrencia, sino proteger correctamente el estado compartido.

### Locks

Los locks se agregaron en las zonas donde distintos threads podían tocar datos compartidos al mismo tiempo.

Los use en estos casos:

- **Persistencia de apuestas:** para evitar que dos clientes escriban al mismo tiempo y dejen datos intercalados
- **Contador / registro de agencias finalizadas:** para que la actualización de cuántas agencias ya notificaron fin sea atómica
- **Habilitación del sorteo:** para asegur de que el cambio de estado ocurra una sola vez y no Haya a carreras
- **Consulta de ganadores:** para evitar responder mientras todavía se está modificando el estado relacionado al sorteo

En resumen, los locks se usaron para proteger las secciones críticas del servidor.


Nota al margen:
Una cosa a notar (negativa) es que empece a codearlo en espaniol por comodidad y luego como el resto de archivos de Server y Client estaban en ingles,
me quedo un codigo mechado con los dos idiomas, cambiar el codigo me implicaba retroceder de la branch ej8 hasta la 5 tratando de no dejar nada 
incoherente, por lo que lo deje con la mezcla de idiomas, en el siguiente TP directamente lo hare todo en ingles para no complciar al corrector.
