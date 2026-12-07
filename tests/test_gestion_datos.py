import json
import tempfile
import unittest
from pathlib import Path

from src.gestion_datos import (
    cargar_dispositivos,
    buscar_dispositivo,
    validar_dispositivo,
    ids_unicos,
)

RUTA_PROYECTO = Path(__file__).resolve().parents[1] / "data" / "dispositivos.json"


class TestGestionDatos(unittest.TestCase):

    def setUp(self):
        """Prepara datos de prueba para cada caso."""
        self.dispositivos = [
            {"id": 1, "nombre": "R1", "tipo": "Router",
             "ip": "192.168.122.20", "estado": "Activo"},
            {"id": 2, "nombre": "R2", "tipo": "Router",
             "ip": "172.16.12.2", "estado": "Activo"},
        ]
        self.valido = {"nombre": "R3", "tipo": "Router",
                       "ip": "192.168.60.1", "estado": "Activo"}

    # --- Pruebas base de la práctica ---------------------------------
    def test_buscar_dispositivo_existente(self):
        resultado = buscar_dispositivo(self.dispositivos, 1)
        self.assertEqual(resultado["nombre"], "R1")

    def test_buscar_dispositivo_inexistente(self):
        resultado = buscar_dispositivo(self.dispositivos, 99)
        self.assertIsNone(resultado)

    def test_validar_dispositivo_correcto(self):
        self.assertTrue(validar_dispositivo(self.valido))

    def test_validar_dispositivo_incompleto(self):
        dispositivo = dict(self.valido)
        del dispositivo["estado"]
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_cargar_dispositivos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "datos.json"
            with ruta.open("w", encoding="utf-8") as archivo:
                json.dump(self.dispositivos, archivo)
            resultado = cargar_dispositivos(ruta)
        self.assertEqual(len(resultado), 2)
        self.assertEqual(resultado[0]["nombre"], "R1")

    # --- Pruebas adicionales (Parte 6) -------------------------------
    def test_validar_nombre_vacio(self):
        dispositivo = dict(self.valido, nombre="   ")
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_validar_ip_vacia(self):
        dispositivo = dict(self.valido, ip="")
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_validar_campo_tipo_incorrecto(self):
        dispositivo = dict(self.valido, tipo=123)
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_validar_ip_formato_invalido(self):
        dispositivo = dict(self.valido, ip="192.168.300.1")
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_validar_estado_desconocido(self):
        dispositivo = dict(self.valido, estado="Encendido")
        self.assertFalse(validar_dispositivo(dispositivo))

    def test_buscar_en_lista_vacia(self):
        self.assertIsNone(buscar_dispositivo([], 1))

    def test_ids_repetidos(self):
        repetidos = self.dispositivos + [dict(self.dispositivos[0])]
        self.assertTrue(ids_unicos(self.dispositivos))
        self.assertFalse(ids_unicos(repetidos))

    def test_cargar_archivo_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            cargar_dispositivos("no_existe.json")

    def test_json_del_proyecto(self):
        """El archivo real del proyecto es válido: IDs únicos y datos completos."""
        dispositivos = cargar_dispositivos(RUTA_PROYECTO)
        self.assertTrue(ids_unicos(dispositivos))
        for dispositivo in dispositivos:
            self.assertTrue(validar_dispositivo(dispositivo), dispositivo["nombre"])


if __name__ == "__main__":
    unittest.main()
