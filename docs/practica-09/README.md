# Práctica 11-12 — Pruebas con Postman, manejo de errores e integración final

**Asignatura:** Automatización de Infraestructura Digital I · **Grupo:** 3IRI2V

**Equipo:** Acevedo Medina Juan José · Araiza Obispo Ehulises Giovanny · Bello Guerrero Leslye Alejandra · Conde Gómez Génesis Alejandra

## Objetivo
Validar el sistema completo con pruebas funcionales y de error desde Postman, mejorar el manejo de errores de la API Flask y documentar el proyecto integrador final.

## Parte 1. Integración del proyecto
| Componente | Ubicación | Estado |
|------------|-----------|--------|
| Topologías GNS3 | `docs/practica-02/`, `docs/practica-05/`, `docs/practica-06/` | Integradas |
| Scripts de automatización (Telnet) | `src/automatizacion_telnet.py`, `src/practica_06/` | Integrados |
| Datos JSON | `data/dispositivos.json` | 7 dispositivos de las topologías |
| API Flask | `src/api/app.py` | Funcional |
| Operaciones CRUD | GET, POST, PUT, DELETE | Funcionales |

**Ajustes identificados antes de las pruebas finales:** un método no permitido (405) o una ruta inexistente respondían con una página HTML de Flask en lugar de JSON; un JSON mal formado devolvía el mismo mensaje que un cuerpo que no era objeto; los datos incompletos solo indicaban el primer campo faltante; y las respuestas de error no tenían el campo `mensaje`. Se corrigieron en la Parte 4.

## Parte 2. Colección de Postman
Colección **Proyecto Integrador - Automatización de Redes** (`Proyecto-Integrador.postman_collection.json`, importable en Postman con *Import*). Usa la variable de colección `base_url = http://127.0.0.1:5000`. Las solicitudes con cuerpo llevan el encabezado `Content-Type: application/json` y el cuerpo en *raw → JSON*. Cada solicitud incluye *tests* que comprueban el código HTTP esperado y que la respuesta sea JSON.

| Carpeta | Solicitudes |
|---------|-------------|
| 1. Pruebas funcionales (CRUD) | 01 Consultar todos · 02 Consultar uno · 03 Registrar · 04 Actualizar · 05 Verificar actualización · 06 Eliminar · 07 Verificar eliminación |
| 2. Manejo de errores | 08 Dispositivo inexistente · 09 Información incompleta · 10 JSON inválido · 11 Actualizar inexistente · 12 Método no permitido |

## Parte 3 y 4. Manejo de errores en Flask
Todos los errores responden con JSON de la forma:
```json
{ "error": "Dispositivo no encontrado", "mensaje": "No existe un dispositivo con el identificador 99" }
```

| Situación | Condición que lo provoca | Cómo se detecta en `app.py` | Código |
|-----------|--------------------------|-----------------------------|--------|
| Dispositivo inexistente | El ID de la URL no está en el JSON | `buscar_dispositivo()` devuelve `None` → `no_encontrado(id)` | 404 |
| Datos incompletos | Falta nombre, tipo, ip o estado, o están vacíos | `revisar_campos()` lista los campos faltantes | 400 |
| JSON inválido | El cuerpo no se puede interpretar como JSON | `request.get_json(silent=True)` devuelve `None` en `leer_json()` | 400 |
| Sin `Content-Type: application/json` | El cliente no indica que envía JSON | `request.is_json` es falso | 400 |
| IP o estado no válidos | IP mal escrita o estado distinto de Activo/Inactivo | `validar_dispositivo()` de la Práctica 7-8 | 400 |
| Actualizar inexistente | PUT a un ID que no existe | `buscar_dispositivo()` → `no_encontrado(id)` | 404 |
| IP duplicada | POST con una IP ya registrada | Se compara con las IPs existentes | 409 |
| Método no permitido | Por ejemplo `DELETE /api/dispositivos` | `@app.errorhandler(405)` | 405 |
| Ruta inexistente | Por ejemplo `/api/routers` | `@app.errorhandler(404)` | 404 |
| Error inesperado | Excepción no prevista (archivo dañado, etc.) | `@app.errorhandler(Exception)` | 500 |

## Parte 5. Tabla de pruebas (Postman)
Ejecutadas el 06/12/2026 en Postman contra la API corriendo en `127.0.0.1:5000`, partiendo del inventario de 7 dispositivos.

| No. | Prueba | Solicitud | Resultado esperado | Resultado obtenido | Clasificación |
|-----|--------|-----------|--------------------|--------------------|---------------|
| 1 | Consultar dispositivos | GET `/api/dispositivos` | 200 OK | 200 OK, lista de 7 dispositivos | Exitosa |
| 2 | Consultar dispositivo existente | GET `/api/dispositivos/1` | 200 OK | 200 OK, datos de R1 | Exitosa |
| 3 | Registrar dispositivo | POST `/api/dispositivos` (Router-R3) | 201 Created | 201 Created, ID 8 | Exitosa |
| 4 | Actualizar dispositivo | PUT `/api/dispositivos/1` (estado Inactivo) | 200 OK | 200 OK; GET posterior confirma *Inactivo* | Exitosa |
| 5 | Eliminar dispositivo | DELETE `/api/dispositivos/1` | 200 OK o 204 | 200 OK; GET posterior devuelve 404 | Exitosa |
| 6 | Consultar dispositivo inexistente | GET `/api/dispositivos/99` | 404 Not Found | 404 con `error` y `mensaje` en JSON | Exitosa |
| 7 | Registrar información incompleta | POST sin `ip` ni `estado` | 400 Bad Request | 400, indica todos los campos faltantes | Corregida |
| 8 | Enviar JSON inválido | POST con JSON sin cerrar | 400 Bad Request | 400 "JSON inválido" | Corregida |
| 9 | Utilizar método no permitido | DELETE `/api/dispositivos` | 405 Method Not Allowed | 405 en JSON | Corregida |
| 10 | Actualizar dispositivo inexistente | PUT `/api/dispositivos/99` | 404 Not Found | 404 en JSON | Exitosa |

**Resumen:** 10 de 10 pruebas con el resultado esperado; **0 fallidas**. Las pruebas 7, 8 y 9 se clasifican como *corregidas*: antes de esta práctica, el 405 regresaba una página HTML de Flask, el JSON inválido tenía un mensaje genérico y los datos incompletos solo indicaban el primer campo faltante; después de los ajustes devuelven JSON claro con el código correcto. Las demás ya funcionaban desde la Práctica 9-10. Para DELETE se eligió **200 OK** en lugar de 204 para poder devolver en el cuerpo el dispositivo eliminado como confirmación.

**Pruebas unitarias:** `python -m unittest discover -s tests -v` → **29 pruebas OK** (14 de `test_gestion_datos.py` y 15 de `test_api.py`, de las cuales 5 son nuevas para el manejo de errores).

Después de las pruebas se restauró `data/dispositivos.json` a su contenido del repositorio.

## Parte 6. Guion de la demostración
1. **Infraestructura simulada:** abrir en GNS3 las topologías de la Práctica 6 (R1, R2, switches, PCs, NAT y NetworkAutomation) y explicar su direccionamiento.
2. **Automatización con Python:** mostrar y ejecutar `src/practica_06/topologia_1_routers.py` desde el NAC; verificar con `show ip interface brief`.
3. **Gestión de información:** abrir `data/dispositivos.json` y explicar sus campos.
4. **API REST:** `python src/api/app.py` y mostrar la tabla de endpoints.
5. **Postman:** ejecutar *01 Consultar todos*, *03 Registrar* o *04 Actualizar* y *08 Dispositivo inexistente*; explicar los códigos 200, 201 y 404.
6. **Conclusión:** problema resuelto, aprendizajes, dificultades y mejoras (ver README general).

## Conclusiones del equipo
A lo largo de la asignatura pasamos de configurar routers escribiendo comando por comando a hacerlo con scripts de Python, y de tener la información de la red dispersa a tenerla en un inventario JSON validado y accesible mediante una API REST. Aprendimos a construir y verificar topologías en GNS3, a automatizar configuraciones por Telnet, a organizar datos en formatos estándar, a desarrollar y probar una API con Flask y a comprobarla con Postman. También vimos que una API no está terminada solo porque funciona en el caso ideal: tiene que responder de forma clara y con el código correcto cuando el cliente se equivoca. Trabajar en un solo repositorio con Git y GitHub nos obligó a organizar y documentar cada práctica para que todo el equipo pudiera continuarla.

**Dificultades:** la conexión entre GNS3 y su VM, darle IP al contenedor NetworkAutomation, `telnetlib` retirado en Python 3.13, y probar POST, PUT y DELETE antes de tener Postman.

**Mejoras propuestas:** SSH con Netmiko en lugar de Telnet; que la API ejecute los scripts sobre los dispositivos activos; base de datos SQLite; autenticación por token; y monitoreo del estado real de los equipos (ping o SNMP).

## Bibliografía
- Pallets Projects. (2026). *Flask Documentation (3.1.x): Handling Application Errors*. https://flask.palletsprojects.com/en/stable/errorhandling/
- Postman, Inc. (2026). *Postman Learning Center: Send requests, write tests and import collections*. https://learning.postman.com/
- MDN Web Docs. *HTTP response status codes*. https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
- Python Software Foundation. (2026). *unittest — Unit testing framework*. https://docs.python.org/3/library/unittest.html
- Edelman, J., Lowe, S. S. y Oswalt, M. (2018). *Network Programmability and Automation*. O'Reilly Media.
