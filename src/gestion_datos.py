"""Práctica 7-8: funciones para leer, consultar y validar la información
de los dispositivos de red guardada en data/dispositivos.json."""
import ipaddress
import json
from pathlib import Path

CAMPOS_OBLIGATORIOS = ["nombre", "tipo", "ip", "estado"]
ESTADOS_VALIDOS = ["Activo", "Inactivo"]


def cargar_dispositivos(ruta):
    """Lee el archivo JSON y devuelve la lista de dispositivos."""
    ruta = Path(ruta)
    with ruta.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def buscar_dispositivo(dispositivos, identificador):
    """Busca un dispositivo por su ID. Devuelve el diccionario o None."""
    for dispositivo in dispositivos:
        if dispositivo["id"] == identificador:
            return dispositivo
    return None


def validar_dispositivo(dispositivo):
    """Comprueba que los campos obligatorios existan, sean texto no vacío,
    que la IP tenga formato IPv4 válido y que el estado sea Activo/Inactivo."""
    for campo in CAMPOS_OBLIGATORIOS:
        if campo not in dispositivo:
            return False
        if not isinstance(dispositivo[campo], str):
            return False
        if not dispositivo[campo].strip():
            return False

    try:
        ipaddress.IPv4Address(dispositivo["ip"].strip())
    except ValueError:
        return False

    if dispositivo["estado"].strip() not in ESTADOS_VALIDOS:
        return False

    return True


def ids_unicos(dispositivos):
    """Devuelve True si ningún identificador se repite en la lista."""
    ids = [dispositivo["id"] for dispositivo in dispositivos]
    return len(ids) == len(set(ids))
