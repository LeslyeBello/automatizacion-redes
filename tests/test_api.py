"""Pruebas de la API Flask (Práctica 9-10) con el cliente de pruebas de Flask.
Usan una copia temporal de los datos para no modificar data/dispositivos.json."""
import json
import tempfile
import unittest
from pathlib import Path

from src.api import app as api


class TestApiDispositivos(unittest.TestCase):

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "dispositivos.json"
        datos = [
            {"id": 1, "nombre": "R1", "tipo": "Router",
             "ip": "192.168.122.20", "estado": "Activo"},
            {"id": 2, "nombre": "R2", "tipo": "Router",
             "ip": "172.16.12.2", "estado": "Activo"},
        ]
        self.ruta.write_text(json.dumps(datos), encoding="utf-8")
        self.ruta_original = api.RUTA_DATOS
        api.RUTA_DATOS = self.ruta
        self.cliente = api.app.test_client()
        self.nuevo = {"nombre": "Router-R3", "tipo": "Router",
                      "ip": "192.168.1.5", "estado": "Activo"}

    def tearDown(self):
        api.RUTA_DATOS = self.ruta_original
        self.carpeta.cleanup()

    def test_inicio(self):
        r = self.cliente.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["estado"], "Funcionando")

    def test_listar(self):
        r = self.cliente.get("/api/dispositivos")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.get_json()), 2)

    def test_obtener_existente_e_inexistente(self):
        self.assertEqual(self.cliente.get("/api/dispositivos/1").status_code, 200)
        self.assertEqual(self.cliente.get("/api/dispositivos/99").status_code, 404)

    def test_crear_guarda_en_archivo(self):
        r = self.cliente.post("/api/dispositivos", json=self.nuevo)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["dispositivo"]["id"], 3)
        guardados = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertEqual(guardados[-1]["nombre"], "Router-R3")

    def test_crear_incompleto(self):
        datos = dict(self.nuevo)
        del datos["ip"]
        self.assertEqual(self.cliente.post("/api/dispositivos", json=datos).status_code, 400)

    def test_crear_sin_json(self):
        r = self.cliente.post("/api/dispositivos", data="hola")
        self.assertEqual(r.status_code, 400)

    def test_crear_ip_repetida(self):
        datos = dict(self.nuevo, ip="192.168.122.20")
        self.assertEqual(self.cliente.post("/api/dispositivos", json=datos).status_code, 409)

    def test_actualizar(self):
        datos = dict(self.nuevo, estado="Inactivo")
        r = self.cliente.put("/api/dispositivos/2", json=datos)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.cliente.get("/api/dispositivos/2").get_json()["estado"], "Inactivo")

    def test_actualizar_inexistente(self):
        self.assertEqual(self.cliente.put("/api/dispositivos/99", json=self.nuevo).status_code, 404)

    def test_eliminar(self):
        self.assertEqual(self.cliente.delete("/api/dispositivos/1").status_code, 200)
        self.assertEqual(self.cliente.get("/api/dispositivos/1").status_code, 404)
        self.assertEqual(self.cliente.delete("/api/dispositivos/1").status_code, 404)


if __name__ == "__main__":
    unittest.main()
