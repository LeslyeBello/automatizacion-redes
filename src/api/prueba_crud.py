"""Prueba las operaciones CRUD contra la API en ejecución (solo biblioteca estándar).

1) En una terminal:   python src/api/app.py
2) En otra terminal:  python src/api/prueba_crud.py
"""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000"


def solicitud(metodo, ruta, datos=None):
    cuerpo = json.dumps(datos).encode("utf-8") if datos is not None else None
    req = urllib.request.Request(BASE + ruta, data=cuerpo, method=metodo,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            codigo, texto = resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        codigo, texto = err.code, err.read().decode("utf-8")
    print(f"\n>>> {metodo} {ruta}" + (f"  {json.dumps(datos, ensure_ascii=False)}" if datos else ""))
    print(f"<<< {codigo}")
    print(texto.strip())
    return codigo, json.loads(texto)


router_r3 = {"nombre": "Router-R3", "tipo": "Router", "ip": "192.168.1.5", "estado": "Activo"}

solicitud("GET", "/")
solicitud("GET", "/api/dispositivos")
solicitud("GET", "/api/dispositivos/1")
solicitud("GET", "/api/dispositivos/99")

_, creado = solicitud("POST", "/api/dispositivos", router_r3)
nuevo_id = creado["dispositivo"]["id"]
solicitud("POST", "/api/dispositivos", {"nombre": "Router-R4", "tipo": "Router"})

solicitud("PUT", f"/api/dispositivos/{nuevo_id}", dict(router_r3, estado="Inactivo"))
solicitud("GET", f"/api/dispositivos/{nuevo_id}")
solicitud("PUT", "/api/dispositivos/99", router_r3)
solicitud("PUT", f"/api/dispositivos/{nuevo_id}", {"nombre": "Router-R3"})

_, temporal = solicitud("POST", "/api/dispositivos",
                        {"nombre": "SW-Temporal", "tipo": "Switch", "ip": "192.168.1.6", "estado": "Activo"})
solicitud("DELETE", f"/api/dispositivos/{temporal['dispositivo']['id']}")
solicitud("DELETE", f"/api/dispositivos/{temporal['dispositivo']['id']}")
solicitud("GET", "/api/dispositivos")
