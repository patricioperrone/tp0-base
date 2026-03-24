import csv
import datetime
import time
import json


""" Bets storage location. """
STORAGE_FILEPATH = "./bets.csv"
""" Simulated winner number in the lottery contest. """
LOTTERY_WINNER_NUMBER = 7574


""" A lottery bet registry. """
class Bet:
    def __init__(self, agency: str, first_name: str, last_name: str, document: str, birthdate: str, number: str):
        """
        agency must be passed with integer format.
        birthdate must be passed with format: 'YYYY-MM-DD'.
        number must be passed with integer format.
        """
        self.agency = int(agency)
        self.first_name = first_name
        self.last_name = last_name
        self.document = document
        self.birthdate = datetime.date.fromisoformat(birthdate)
        self.number = int(number)

""" Checks whether a bet won the prize or not. """
def has_won(bet: Bet) -> bool:
    return bet.number == LOTTERY_WINNER_NUMBER

"""
Persist the information of each bet in the STORAGE_FILEPATH file.
Not thread-safe/process-safe.
"""
def store_bets(bets: list[Bet]) -> None:
    with open(STORAGE_FILEPATH, 'a+') as file:
        writer = csv.writer(file, quoting=csv.QUOTE_MINIMAL)
        for bet in bets:
            writer.writerow([bet.agency, bet.first_name, bet.last_name,
                             bet.document, bet.birthdate, bet.number])

"""
Loads the information all the bets in the STORAGE_FILEPATH file.
Not thread-safe/process-safe.
"""
def load_bets() -> list[Bet]:
    with open(STORAGE_FILEPATH, 'r') as file:
        reader = csv.reader(file, quoting=csv.QUOTE_MINIMAL)
        for row in reader:
            yield Bet(row[0], row[1], row[2], row[3], row[4], row[5])

def deserializar_apuesta(mensaje: str) -> Bet:
    try:
        data = json.loads(mensaje)
    except json.JSONDecodeError:
        raise ValueError('No fue posible deserializar la apuesta desde JSON')

    campos_obligatorios = [
        'agencia',
        'nombre',
        'apellido',
        'documento',
        'nacimiento',
        'numero',
    ]

    for campo in campos_obligatorios:
        if campo not in data:
            raise ValueError(f'Falta el campo obligatorio: {campo}')

    return Bet(
        agency=data['agencia'],
        first_name=data['nombre'],
        last_name=data['apellido'],
        document=data['documento'],
        birthdate=data['nacimiento'],
        number=data['numero'],
    )

def deserializar_batch(msg):
    try:
        data = json.loads(msg)
    except json.JSONDecodeError as e:
        raise ValueError(f'batch inválido: {e}')

    if not isinstance(data, list):
        raise ValueError('batch inválido: se esperaba una lista')

    if len(data) == 0:
        raise ValueError('batch inválido: lista vacía')

    apuestas = []
    for item in data:
        apuesta = deserializar_apuesta(json.dumps(item))
        apuestas.append(apuesta)

    return apuestas

