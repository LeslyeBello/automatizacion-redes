"""Prueba rápida: carga el JSON del proyecto y consulta un dispositivo."""
from pathlib import Path

from gestion_datos import (
    cargar_dispositivos,
    buscar_dispositivo,
    validar_dispositivo,
    ids_unicos,
)

ruta = Path(__file__).resolve().parents[1] / "data" / "dispositivos.json"

dispositivos = cargar_dispositivos(ruta)
print(f"Dispositivos cargados: {len(dispositivos)}")
print(f"IDs únicos: {ids_unicos(dispositivos)}")

resultado = buscar_dispositivo(dispositivos, 1)
print(f"Dispositivo con ID 1: {resultado}")

for dispositivo in dispositivos:
    estado = "válido" if validar_dispositivo(dispositivo) else "INVÁLIDO"
    print(f"  {dispositivo['id']:>2}  {dispositivo['nombre']:<20} {estado}")
