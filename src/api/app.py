"""API REST con Flask para administrar los dispositivos de red del proyecto
integrador (operaciones CRUD sobre data/dispositivos.json).

Práctica 9-10: endpoints CRUD.
Práctica 11-12: manejo de errores controlado (400, 404, 405, 409, 500) con
respuestas JSON de la forma {"error": ..., "mensaje": ...}.

Ejecutar desde la raíz del repositorio:
    python src/api/app.py
"""
import json
import sys
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

# Permite importar src/gestion_datos.py (funciones de la Práctica 7-8)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestion_datos import buscar_dispositivo, validar_dispositivo  # noqa: E402

app = Flask(__name__)
app.json.ensure_ascii = False  # muestra acentos tal cual en las respuestas
app.json.sort_keys = False     # conserva el orden de los campos

# Localizar el archivo dispositivos.json
RUTA_DATOS = Path(__file__).resolve().parents[2] / "data" / "dispositivos.json"

CAMPOS = ["nombre", "tipo", "ip", "estado"]


# ---------------------------------------------------------------------------
# Manejo de errores
# ---------------------------------------------------------------------------
def respuesta_error(codigo, error, mensaje):
    """Respuesta JSON uniforme para cualquier error."""
    return jsonify({"error": error, "mensaje": mensaje}), codigo


def no_encontrado(id):
    return respuesta_error(
        404, "Dispositivo no encontrado",
        f"No existe un dispositivo con el identificador {id}")


@app.errorhandler(404)
def ruta_no_encontrada(_error):
    return respuesta_error(404, "Recurso no encontrado",
                           f"La ruta {request.path} no existe en la API")


@app.errorhandler(405)
def metodo_no_permitido(_error):
    return respuesta_error(
        405, "Método no permitido",
        f"El método {request.method} no está permitido en {request.path}")


@app.errorhandler(HTTPException)
def error_http(error):
    return respuesta_error(error.code, error.name, error.description)


@app.errorhandler(Exception)
def error_interno(_error):
    return respuesta_error(500, "Error interno del servidor",
                           "Ocurrió un problema al procesar la solicitud")


def leer_json():
    """Obtiene el cuerpo JSON. Devuelve (datos, None) o (None, respuesta_error)."""
    if not request.is_json:
        return None, respuesta_error(
            400, "Formato incorrecto",
            "El encabezado Content-Type debe ser application/json")
    datos = request.get_json(silent=True)
    if datos is None:
        return None, respuesta_error(
            400, "JSON inválido",
            "El cuerpo de la solicitud no tiene un formato JSON válido")
    if not isinstance(datos, dict):
        return None, respuesta_error(
            400, "Formato incorrecto",
            "Se esperaba un objeto JSON con los datos del dispositivo")
    return datos, None


def revisar_campos(datos):
    """Comprueba los campos obligatorios. Devuelve una respuesta de error o None."""
    faltantes = [c for c in CAMPOS
                 if c not in datos or not isinstance(datos[c], str) or not datos[c].strip()]
    if faltantes:
        return respuesta_error(
            400, "Solicitud incorrecta",
            "Los campos nombre, tipo, ip y estado son obligatorios. "
            f"Faltan o están vacíos: {', '.join(faltantes)}")
    if not validar_dispositivo(datos):
        return respuesta_error(
            400, "Solicitud incorrecta",
            "La dirección IP no es válida o el estado no es Activo/Inactivo")
    return None


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
def cargar_dispositivos():
    """Lee los dispositivos almacenados en JSON."""
    with RUTA_DATOS.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def guardar_dispositivos(dispositivos):
    """Guarda los cambios en el archivo JSON."""
    with RUTA_DATOS.open("w", encoding="utf-8") as archivo:
        json.dump(dispositivos, archivo, indent=4, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensaje": "API de automatizacion de redes",
        "estado": "Funcionando"
    })


# READ: consultar todos los dispositivos
@app.route("/api/dispositivos", methods=["GET"])
def obtener_dispositivos():
    return jsonify(cargar_dispositivos()), 200


# READ: consultar un dispositivo por identificador
@app.route("/api/dispositivos/<int:id>", methods=["GET"])
def obtener_dispositivo(id):
    dispositivo = buscar_dispositivo(cargar_dispositivos(), id)
    if dispositivo is None:
        return no_encontrado(id)
    return jsonify(dispositivo), 200


# CREATE: registrar un nuevo dispositivo
@app.route("/api/dispositivos", methods=["POST"])
def agregar_dispositivo():
    nuevo, error = leer_json()
    if error:
        return error
    error = revisar_campos(nuevo)
    if error:
        return error

    dispositivos = cargar_dispositivos()
    if any(d["ip"] == nuevo["ip"].strip() for d in dispositivos):
        return respuesta_error(
            409, "Conflicto",
            f"Ya existe un dispositivo con la IP {nuevo['ip'].strip()}")

    registro = {"id": max([d["id"] for d in dispositivos], default=0) + 1}
    registro.update({campo: nuevo[campo].strip() for campo in CAMPOS})
    for extra in ("modelo", "funcion"):  # campos opcionales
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
    datos, error = leer_json()
    if error:
        return error
    error = revisar_campos(datos)
    if error:
        return error

    dispositivos = cargar_dispositivos()
    dispositivo = buscar_dispositivo(dispositivos, id)
    if dispositivo is None:
        return no_encontrado(id)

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
        return no_encontrado(id)

    dispositivos.remove(dispositivo)
    guardar_dispositivos(dispositivos)
    return jsonify({
        "mensaje": "Dispositivo eliminado correctamente",
        "dispositivo": dispositivo
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
