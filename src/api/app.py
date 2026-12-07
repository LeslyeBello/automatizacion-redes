"""Práctica 9-10: API REST con Flask para administrar los dispositivos de red
del proyecto integrador (operaciones CRUD sobre data/dispositivos.json).

Ejecutar desde la raíz del repositorio:
    python src/api/app.py
"""
import json
import sys
from pathlib import Path

from flask import Flask, jsonify, request

# Permite importar src/gestion_datos.py (funciones de la Práctica 7-8)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestion_datos import buscar_dispositivo, validar_dispositivo  # noqa: E402

app = Flask(__name__)
app.json.ensure_ascii = False  # muestra acentos tal cual en las respuestas
app.json.sort_keys = False     # conserva el orden de los campos

# Localizar el archivo dispositivos.json
RUTA_DATOS = Path(__file__).resolve().parents[2] / "data" / "dispositivos.json"

CAMPOS = ["nombre", "tipo", "ip", "estado"]


def cargar_dispositivos():
    """Lee los dispositivos almacenados en JSON."""
    with RUTA_DATOS.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def guardar_dispositivos(dispositivos):
    """Guarda los cambios en el archivo JSON."""
    with RUTA_DATOS.open("w", encoding="utf-8") as archivo:
        json.dump(dispositivos, archivo, indent=4, ensure_ascii=False)


def revisar_datos(datos):
    """Comprueba el JSON recibido. Devuelve un mensaje de error o None."""
    if not isinstance(datos, dict):
        return "Se requiere un objeto JSON válido"
    for campo in CAMPOS:
        if campo not in datos:
            return f"Falta el campo obligatorio: {campo}"
        if not isinstance(datos[campo], str) or not datos[campo].strip():
            return f"El campo {campo} no puede estar vacío"
    if not validar_dispositivo(datos):
        return "Dirección IP no válida o estado distinto de Activo/Inactivo"
    return None


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensaje": "API de automatizacion de redes",
        "estado": "Funcionando"
    })


# READ: consultar todos los dispositivos
@app.route("/api/dispositivos", methods=["GET"])
def obtener_dispositivos():
    dispositivos = cargar_dispositivos()
    return jsonify(dispositivos), 200


# READ: consultar un dispositivo por identificador
@app.route("/api/dispositivos/<int:id>", methods=["GET"])
def obtener_dispositivo(id):
    dispositivo = buscar_dispositivo(cargar_dispositivos(), id)
    if dispositivo is None:
        return jsonify({"error": "Dispositivo no encontrado"}), 404
    return jsonify(dispositivo), 200


# CREATE: registrar un nuevo dispositivo
@app.route("/api/dispositivos", methods=["POST"])
def agregar_dispositivo():
    nuevo = request.get_json(silent=True)
    error = revisar_datos(nuevo)
    if error:
        return jsonify({"error": error}), 400

    dispositivos = cargar_dispositivos()
    if any(d["ip"] == nuevo["ip"].strip() for d in dispositivos):
        return jsonify({"error": "Ya existe un dispositivo con esa IP"}), 409

    registro = {"id": max([d["id"] for d in dispositivos], default=0) + 1}
    registro.update({campo: nuevo[campo].strip() for campo in CAMPOS})
    # Campos opcionales que también se aceptan
    for extra in ("modelo", "funcion"):
        if isinstance(nuevo.get(extra), str):
            registro[extra] = nuevo[extra].strip()

    dispositivos.append(registro)
    guardar_dispositivos(dispositivos)
    return jsonify({
        "mensaje": "Dispositivo registrado correctamente",
        "dispositivo": registro
    }), 201


# UPDATE: actualizar la información de un dispositivo
@app.route("/api/dispositivos/<int:id>", methods=["PUT"])
def actualizar_dispositivo(id):
    datos = request.get_json(silent=True)
    error = revisar_datos(datos)
    if error:
        return jsonify({"error": error}), 400

    dispositivos = cargar_dispositivos()
    dispositivo = buscar_dispositivo(dispositivos, id)
    if dispositivo is None:
        return jsonify({"error": "Dispositivo no encontrado"}), 404

    for campo in CAMPOS:
        dispositivo[campo] = datos[campo].strip()
    guardar_dispositivos(dispositivos)
    return jsonify({
        "mensaje": "Dispositivo actualizado correctamente",
        "dispositivo": dispositivo
    }), 200


# DELETE: eliminar un dispositivo
@app.route("/api/dispositivos/<int:id>", methods=["DELETE"])
def eliminar_dispositivo(id):
    dispositivos = cargar_dispositivos()
    dispositivo = buscar_dispositivo(dispositivos, id)
    if dispositivo is None:
        return jsonify({"error": "Dispositivo no encontrado"}), 404

    dispositivos.remove(dispositivo)
    guardar_dispositivos(dispositivos)
    return jsonify({"mensaje": "Dispositivo eliminado correctamente"}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
