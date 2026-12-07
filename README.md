# Sistema de Automatización y Gestión de Infraestructura de Red

Proyecto integrador de la asignatura **Automatización de Infraestructura Digital I** — Universidad Tecnológica de Matamoros.

**Grupo:** 3IRI2V · **Equipo:** Acevedo Medina Juan José · Araiza Obispo Ehulises Giovanny · Bello Guerrero Leslye Alejandra · Conde Gómez Génesis Alejandra

## Problema que resuelve
Configurar y llevar el control de los equipos de una red a mano es lento y propenso a errores: hay que entrar a cada router, escribir los mismos comandos y anotar en algún lado qué equipos existen, qué IP tienen y si están activos. Este sistema automatiza la configuración de los dispositivos con scripts de Python y centraliza su inventario en una API REST que cualquier cliente puede consultar y modificar.

## Objetivo general
Integrar una infraestructura de red simulada en GNS3, scripts de automatización en Python y una API REST con Flask para configurar dispositivos de red y administrar su información de forma estructurada, validada y documentada en un entorno de desarrollo colaborativo.

## Arquitectura y componentes

```
 ┌─────────────────────────┐      Telnet       ┌───────────────────────────────┐
 │  Scripts de Python      │ ────────────────► │  Red simulada en GNS3         │
 │  src/automatizacion_    │                   │  R1, R2 (Cisco IOSv), S1,     │
 │  telnet.py, practica_06 │                   │  PCs (VPCS), NAT, NAC         │
 └─────────────────────────┘                   └───────────────────────────────┘
              │ inventario
              ▼
 ┌─────────────────────────┐   lee/valida   ┌──────────────────────────┐
 │ data/dispositivos.json  │ ◄────────────► │ src/gestion_datos.py      │
 └─────────────────────────┘                └──────────────────────────┘
              ▲                                          ▲
              │ guarda cambios                           │ reutiliza
 ┌─────────────────────────┐   HTTP + JSON   ┌──────────────────────────┐
 │ API REST Flask          │ ◄─────────────► │ Clientes: Postman,        │
 │ src/api/app.py          │                 │ navegador, prueba_crud.py │
 └─────────────────────────┘                 └──────────────────────────┘
```

| Componente | Ubicación | Función |
|------------|-----------|---------|
| Topologías GNS3 | `docs/practica-02/`, `docs/practica-05/`, `docs/practica-06/` | Infraestructura simulada: enlace punto a punto, LAN con DHCP, dos segmentos LAN y topología OSPF. |
| Scripts de automatización | `src/automatizacion_telnet.py`, `src/practica_06/` | Se conectan por Telnet a R1 y aplican configuraciones (loopbacks, OSPF, interfaces, DHCP). |
| Datos | `data/dispositivos.json` | Inventario de los dispositivos (id, nombre, tipo, IP, estado, modelo, función). |
| Gestión de datos | `src/gestion_datos.py` | Cargar, buscar y validar dispositivos (IP IPv4 válida, estado Activo/Inactivo, IDs únicos). |
| API REST | `src/api/app.py` | CRUD de dispositivos con Flask y manejo de errores 400/404/405/409/500. |
| Pruebas | `tests/`, `docs/practica-09/*.postman_collection.json` | 29 pruebas unitarias y colección de Postman con 12 solicitudes. |

## Herramientas utilizadas
GNS3 y GNS3 VM (VMware), Cisco IOSv / IOSvL2, VPCS, Network Automation Container, Python 3, `telnetlib`, Flask 3.1, `unittest`, Postman, Visual Studio Code, Git y GitHub.

## Instalación y ejecución

```
git clone https://github.com/LeslyeBello/automatizacion-redes.git
cd automatizacion-redes
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

python src/api/app.py            # API en http://127.0.0.1:5000
python -m unittest discover -s tests -v
```

Para los scripts de automatización hace falta la topología de GNS3 encendida y R1 con la configuración base de acceso remoto (ver `docs/practica-06/README.md`). Se ejecutan desde el Network Automation Container: `python src/practica_06/topologia_1_routers.py`. Las credenciales se piden al ejecutar; no están en el código.

## Scripts

| Script | Descripción |
|--------|-------------|
| `src/dispositivos.py` | Representa R1, R2 y S1 con listas y diccionarios y permite buscarlos por nombre (Práctica 3). |
| `src/automatizacion_telnet.py` | Configura Loopback0, Loopback1 y OSPF en R1 por Telnet (Práctica 5). |
| `src/practica_06/conexion.py` | Funciones comunes de conexión Telnet: login, envío de comandos y consultas `show`. |
| `src/practica_06/topologia_1_routers.py` | Enlace punto a punto R1–R2 (172.16.12.0/30). |
| `src/practica_06/topologia_2_lan.py` | Gateway 192.168.50.1/24 y pool DHCP `LAN50`. |
| `src/practica_06/topologia_3_dos_redes.py` | Router entre los segmentos 192.168.60.0/24 y 192.168.70.0/24. |
| `src/gestion_datos.py` | Lectura, búsqueda y validación del inventario JSON (Práctica 7-8). |
| `src/api/app.py` | API REST con Flask (Prácticas 9-10 y 11-12). |
| `src/api/prueba_crud.py` | Cliente en Python que prueba todas las operaciones CRUD. |

## Endpoints de la API
Base: `http://127.0.0.1:5000`

| Método | Endpoint | Operación | Códigos |
|--------|----------|-----------|---------|
| GET | `/` | Comprobar que la API funciona | 200 |
| GET | `/api/dispositivos` | Consultar todos los dispositivos | 200 |
| GET | `/api/dispositivos/<id>` | Consultar un dispositivo | 200, 404 |
| POST | `/api/dispositivos` | Registrar un dispositivo | 201, 400, 409 |
| PUT | `/api/dispositivos/<id>` | Actualizar un dispositivo | 200, 400, 404 |
| DELETE | `/api/dispositivos/<id>` | Eliminar un dispositivo | 200, 404 |

Cualquier error se responde con JSON de la forma `{"error": "...", "mensaje": "..."}`. Un método no permitido (por ejemplo `DELETE /api/dispositivos`) devuelve 405.

## Pruebas realizadas
- **Pruebas unitarias:** 29 (`python -m unittest discover -s tests -v`): 14 de las funciones de datos y 15 de la API, todas correctas.
- **Postman:** colección *Proyecto Integrador - Automatización de Redes* con 7 pruebas funcionales y 5 de manejo de errores; las 12 obtuvieron el código esperado. Detalle en `docs/practica-09/README.md`.
- **Red:** conectividad, OSPF, DHCP y configuración por scripts verificadas en GNS3 (evidencias en `docs/practica-02/`, `docs/practica-05/` y `docs/practica-06/`).

## Resultados y conclusiones
El sistema cumple su objetivo: los scripts configuran los routers sin escribir los comandos a mano, el inventario está en un formato estándar y validado, y la API permite consultarlo y modificarlo desde cualquier cliente con respuestas y códigos HTTP claros, incluso ante errores. A lo largo del cuatrimestre aprendimos a trabajar en equipo con Git y GitHub, a pasar de configurar equipos manualmente a hacerlo con código, y a probar cada parte antes de integrarla.

**Mejoras posibles:** usar SSH con Netmiko en lugar de Telnet; que la API lance los scripts de configuración sobre los dispositivos activos; usar una base de datos (SQLite) en lugar del archivo JSON; agregar autenticación con tokens a la API; y consultar el estado real de los equipos por ping o SNMP.

## Documentación por práctica

| Práctica | Tema | Carpeta |
|----------|------|---------|
| 2 | Red simulada en GNS3 | `docs/practica-02/` |
| 3 | Representación de dispositivos en Python | `docs/practica-03/` |
| 4 | Comunidades, documentación y recursos | `docs/practica-04/` |
| 5 | Primer script de automatización (Telnet) | `docs/practica-05/` |
| 6 | Scripts para tres topologías | `docs/practica-06/` |
| 7-8 | Datos JSON, pruebas unitarias y diseño de API | `docs/practica-07/` |
| 9-10 | API REST con Flask (CRUD) | `docs/practica-08/` |
| 11-12 | Pruebas con Postman, manejo de errores e integración final | `docs/practica-09/` |

## Seguridad
El repositorio no contiene contraseñas ni tokens: las credenciales de los routers se escriben al ejecutar los scripts. Telnet solo se usa dentro del laboratorio aislado; en una red real se debe usar SSH.

## Historial de avance

#### Práctica 1. Preparación de la estación de automatización de redes

**Estado:** Completada.

Se preparó el entorno de trabajo para desarrollar las prácticas relacionadas con la automatización de redes.

#### Práctica 2. Construcción de la red simulada en GNS3

**Estado:** Completada.

Se construyeron y verificaron las siguientes configuraciones de red:

- Topología básica PC-Switch-PC.
- Topología con dos routers y un switch multicapa.
- Asignación de direccionamiento IP.
- Verificación de conectividad entre dispositivos.
- Configuración del protocolo OSPF.
- Verificación de las tablas de enrutamiento.

#### Práctica 3. Primer programa de Python para representar información de dispositivos

**Estado:** Completada.

**Integrantes:** Juan Acevedo, Leslye Bello, Genesis Conde y Ehulises Araiza.

**Grupo:** 3IRI2V.

**Propósito:** Desarrollar un programa en Python para organizar y representar la información de los routers y switches configurados en la Práctica 2, como preparación para la automatización de redes.

**Actividades realizadas:**

- Se representaron los dispositivos de red mediante listas y diccionarios.
- Se utilizaron ciclos `for` para recorrer la información de los dispositivos.
- Se implementaron estructuras `if` para revisar el estado de los equipos.
- Se utilizaron funciones para organizar y reutilizar el código.
- Se representaron los dispositivos R1, R2 y S1 con sus direcciones IP, estado y funciones.
- Se realizaron pruebas para mostrar los dispositivos, verificar sus datos y evaluar sus estados.

**Conclusión:** Se comprendió la utilidad de las estructuras de datos de Python para organizar la información de una red. Este programa sirve como base para futuras prácticas en las que se buscará obtener información de los dispositivos mediante herramientas de automatización.

#### Práctica 4. Exploración de comunidades, documentación y recursos de colaboración

**Estado:** completado.

Se inició la búsqueda y evaluación de recursos técnicos para resolver dudas de programación y redes. Se consultó la documentación oficial de Python y se organizaron los recursos en la carpeta `docs/practica-04/`.

También se investigarán recursos relacionados con GNS3 y Netmiko, así como comunidades de colaboración para encontrar soluciones a problemas técnicos.

**Siguiente paso:** Completar la documentación de redes y comunidades, evaluar la confiabilidad de los recursos consultados, organizar las evidencias y actualizar los archivos de la práctica.

#### Práctica 5. Mi primer script en Python para la automatización de redes

**Estado:** Completada.

**Propósito:** Pasar de representar dispositivos con Python a enviarles configuraciones. Desde el Network Automation Container (NAC) de GNS3, un script se conecta por Telnet al router Cisco IOSv R1 y lo configura automáticamente.

**Actividades realizadas:**

- Se creó en GNS3 el proyecto `MiPrimerScript` con NAC, NAT Cloud, Ethernet switch y router Cisco IOSv.
- Se configuró DHCP en el NAC (192.168.122.3) y se asignó la IP 192.168.122.70 a la interfaz Gi0/0 de R1.
- Se habilitó el acceso Telnet en R1 con usuario local y contraseña de enable.
- Se desarrolló el script `src/automatizacion_telnet.py` con `telnetlib`, que crea las interfaces Loopback0 (1.1.1.1) y Loopback1 (2.2.2.2) y configura OSPF en el área 0.
- Se ejecutó el script desde el NAC (Python 3.8.5) y se verificó en R1 con `debug telnet`, `show ip interface brief` y `show ip protocols`.

**Relación con el proyecto integrador:** Es la primera interacción automatizada con un dispositivo de red. Sienta la base para usar después herramientas más seguras como SSH y Netmiko.

La documentación completa, la tabla de pruebas y las evidencias están en `docs/practica-05/`.

#### Prácticas 6 a 12
- **Práctica 6:** scripts de Python para tres topologías de GNS3 con un módulo común de conexión (`docs/practica-06/`).
- **Práctica 7-8:** inventario en `data/dispositivos.json`, funciones de gestión de datos, 14 pruebas unitarias, comparación JSON/YAML/XML y diseño de la API (`docs/practica-07/`).
- **Práctica 9-10:** API REST con Flask con operaciones CRUD y persistencia en JSON (`docs/practica-08/`).
- **Práctica 11-12:** pruebas con Postman, manejo de errores e integración final (`docs/practica-09/`).
