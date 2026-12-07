# Práctica 9-10 — API REST con Flask (operaciones CRUD)

**Asignatura:** Automatización de Infraestructura Digital I · **Grupo:** 3IRI2V

**Equipo:** Acevedo Medina Juan José · Araiza Obispo Ehulises Giovanny · Bello Guerrero Leslye Alejandra · Conde Gómez Génesis Alejandra

## 1. Objetivo de la API
Administrar el inventario de dispositivos de red del proyecto integrador (routers, switches, PCs y el contenedor de automatización de nuestras topologías de GNS3) mediante solicitudes HTTP. La API permite consultar, registrar, actualizar y eliminar dispositivos, y guarda los cambios en `data/dispositivos.json`.

## 2. Tecnologías utilizadas
| Tecnología | Uso |
|------------|-----|
| Python 3 | Lenguaje del proyecto. |
| Flask 3.1 | Framework web: recibe las solicitudes HTTP y devuelve respuestas JSON. |
| JSON | Formato de intercambio y de almacenamiento (`dispositivos.json`). |
| `gestion_datos.py` (Práctica 7-8) | Funciones `buscar_dispositivo` y `validar_dispositivo`, reutilizadas por la API. |
| `unittest` | Pruebas unitarias de las funciones y de los endpoints. |
| `urllib` (biblioteca estándar) | Cliente de prueba `prueba_crud.py` para enviar GET, POST, PUT y DELETE mientras se usa Postman en la práctica 11-12. |
| Visual Studio Code, Git y GitHub | Desarrollo y trabajo colaborativo. |

## 3. Estructura de archivos
```
automatizacion-redes/
├── src/
│   ├── api/
│   │   ├── app.py            # Aplicación Flask con los endpoints CRUD
│   │   └── prueba_crud.py    # Cliente que prueba todas las operaciones
│   ├── gestion_datos.py      # Lectura, búsqueda y validación (Práctica 7-8)
│   └── ...
├── data/
│   └── dispositivos.json     # Información que administra la API
├── tests/
│   ├── test_gestion_datos.py # 14 pruebas de la Práctica 7-8
│   └── test_api.py           # 10 pruebas de los endpoints
├── docs/
│   ├── practica-07/
│   └── practica-08/
│       ├── README.md
│       └── evidencias/
└── requirements.txt          # Flask==3.1.3
```

## 4. Instalación de dependencias
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -c "import flask; print('Flask instalado correctamente')"
```
Se dejó en `requirements.txt` solo la dependencia que usa el proyecto (`Flask==3.1.3`); Flask instala sus propias dependencias automáticamente. Si se genera con `pip freeze > requirements.txt` dentro del entorno virtual, también aparecerán Werkzeug, Jinja2, etc.

## 5. Ejecución de Flask
Desde la raíz del repositorio:
```
python src/api/app.py
```
El servidor queda en `http://127.0.0.1:5000/`. Para probar todas las operaciones, en otra terminal:
```
python src/api/prueba_crud.py
```

## 6. Endpoints
| Método | Endpoint | Recibe | Respuesta | Códigos |
|--------|----------|--------|-----------|---------|
| GET | `/` | Nada | Mensaje de que la API funciona. | 200 |
| GET | `/api/dispositivos` | Nada | Lista de todos los dispositivos. | 200 |
| GET | `/api/dispositivos/<id>` | ID en la URL | El dispositivo solicitado. | 200, 404 |
| POST | `/api/dispositivos` | JSON con `nombre`, `tipo`, `ip`, `estado` (opcional `modelo`, `funcion`) | Mensaje y dispositivo creado con su nuevo ID. | 201, 400, 409 |
| PUT | `/api/dispositivos/<id>` | ID en la URL y JSON con los 4 campos | Mensaje y dispositivo actualizado. | 200, 400, 404 |
| DELETE | `/api/dispositivos/<id>` | ID en la URL | Mensaje de confirmación. | 200, 404 |

Las rutas `/api/dispositivos` y `/api/dispositivos/<id>` se repiten, pero no chocan porque cada una atiende un método HTTP distinto.

## 7. Operaciones CRUD
| Operación | Método | Cómo se implementó |
|-----------|--------|--------------------|
| **Create** | POST | `request.get_json(silent=True)` recibe el cuerpo. Se valida que sea un objeto, que tenga los 4 campos de texto no vacíos, que la IP sea IPv4 válida y que el estado sea Activo o Inactivo (`validar_dispositivo`). Si la IP ya existe responde 409. El nuevo ID es el mayor ID + 1 (`max(..., default=0) + 1`). Se agrega con `append()` y se guarda. |
| **Read** | GET | `cargar_dispositivos()` lee el JSON. Para un ID se usa `buscar_dispositivo()`; si devuelve `None` se responde 404. |
| **Update** | PUT | Se valida el cuerpo igual que en POST, se busca el dispositivo y se reemplazan `nombre`, `tipo`, `ip` y `estado`; los campos `modelo` y `funcion` se conservan. |
| **Delete** | DELETE | Se busca el dispositivo, se quita con `remove()` y se guarda el archivo. |

`guardar_dispositivos()` escribe con `indent=4` y `ensure_ascii=False` para que el archivo siga siendo legible y conserve los acentos.

**Mejoras respecto al código de ejemplo:** se reutilizan las funciones probadas de la práctica anterior en vez de repetir la búsqueda; la validación también rechaza IPs mal escritas y estados inválidos; se evita registrar dos dispositivos con la misma IP; y el registro nuevo se arma solo con campos conocidos, para que el cliente no pueda mandar su propio `id`.

## 8. Ejemplos de solicitudes y respuestas

**POST `/api/dispositivos`**
```json
{ "nombre": "Router-R3", "tipo": "Router", "ip": "192.168.1.5", "estado": "Activo" }
```
Respuesta `201 Created`:
```json
{
  "mensaje": "Dispositivo registrado correctamente",
  "dispositivo": { "id": 8, "nombre": "Router-R3", "tipo": "Router", "ip": "192.168.1.5", "estado": "Activo" }
}
```

**POST con datos incompletos** `{"nombre": "Router-R4", "tipo": "Router"}` → `400`:
```json
{ "error": "Falta el campo obligatorio: ip" }
```

**PUT `/api/dispositivos/8`** con `"estado": "Inactivo"` → `200`:
```json
{
  "mensaje": "Dispositivo actualizado correctamente",
  "dispositivo": { "id": 8, "nombre": "Router-R3", "tipo": "Router", "ip": "192.168.1.5", "estado": "Inactivo" }
}
```

**GET `/api/dispositivos/99`** o **PUT/DELETE** de un ID inexistente → `404`:
```json
{ "error": "Dispositivo no encontrado" }
```

**DELETE `/api/dispositivos/9`** → `200`:
```json
{ "mensaje": "Dispositivo eliminado correctamente" }
```

## 9. Evidencias de ejecución
Archivos en [`evidencias/`](evidencias/):

| Archivo | Contenido |
|---------|-----------|
| `01-servidor-flask.txt` | Arranque de Flask y registro de cada solicitud con su código (200, 201, 400, 404). |
| `02-pruebas-crud.txt` | Las 14 solicitudes de `prueba_crud.py` con sus respuestas completas. |
| `03-pruebas-unitarias.txt` | `python -m unittest discover -s tests -v`: **24 pruebas OK** (14 de la Práctica 7-8 + 10 de la API). |
| `04-persistencia-reinicio.txt` | Después de detener y volver a iniciar Flask, `GET /api/dispositivos/8` sigue devolviendo Router-R3 con estado Inactivo. |
| `05-dispositivos-final.json` | Estado final del archivo de datos después de las operaciones CRUD. |

Secuencia probada: se creó **Router-R3** (ID 8), se rechazó un registro incompleto, se actualizó Router-R3 a *Inactivo* y se comprobó con GET, se rechazaron un PUT a un ID inexistente y un PUT incompleto, se creó **SW-Temporal** (ID 9) y se eliminó, y un segundo DELETE del mismo ID devolvió 404. `data/dispositivos.json` quedó con 8 dispositivos.

**Pruebas unitarias (Parte 6):** las 14 pruebas de `test_gestion_datos.py` siguen pasando después de integrar la API, porque `gestion_datos.py` no se modificó. Se agregó `tests/test_api.py`, que usa el cliente de pruebas de Flask y un archivo temporal para no alterar los datos reales.

## 10. Conclusiones del equipo
- **Función de Flask:** convierte nuestras funciones de Python en un servicio web: asocia cada URL y método HTTP con una función, recibe el JSON del cliente y devuelve la respuesta con su código de estado.
- **GET, POST, PUT y DELETE:** GET solo consulta y no cambia nada; POST crea un registro nuevo (201); PUT reemplaza los datos de uno existente; DELETE lo elimina. Así, la misma URL hace cosas distintas según el método.
- **Comunicación cliente-API:** el cliente (navegador, script o Postman) manda una solicitud HTTP con método, URL y, si hace falta, un cuerpo JSON; la API la procesa y responde con un código (200, 201, 400, 404, 409) y un cuerpo JSON.
- **Importancia de JSON:** es el mismo formato en el archivo de datos, en lo que manda el cliente y en lo que responde la API, así que no hay que convertir nada y cualquier lenguaje o herramienta lo entiende.
- **Conservación de la información:** cada POST, PUT o DELETE llama a `guardar_dispositivos()`, que reescribe `dispositivos.json`; por eso los cambios siguen ahí después de reiniciar el servidor, como se comprobó.
- **Dificultades:** probar POST, PUT y DELETE sin Postman (se resolvió con `prueba_crud.py`); que las pruebas de la API no modificaran el archivo real (se usó un archivo temporal); importar `gestion_datos.py` desde `src/api/`; y evitar IPs duplicadas o mal escritas.
- **Ventajas de la API:** un solo punto de acceso para consultar y modificar el inventario de la red desde cualquier cliente, con validación centralizada; más adelante puede alimentar los scripts de automatización (por ejemplo, conectarse solo a los dispositivos *Activos*).

## Bibliografía
- Pallets Projects. (2026). *Flask Documentation (3.1.x)*. https://flask.palletsprojects.com/
- Pallets Projects. (2026). *Flask: Testing Flask Applications*. https://flask.palletsprojects.com/en/stable/testing/
- Python Software Foundation. (2026). *json*, *unittest* y *urllib.request*. https://docs.python.org/3/library/
- MDN Web Docs. *HTTP request methods* y *HTTP response status codes*. https://developer.mozilla.org/en-US/docs/Web/HTTP
- Grinberg, M. (2018). *Flask Web Development* (2.ª ed.). O'Reilly Media.
