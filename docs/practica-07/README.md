# Práctica 7-8 — Gestión de datos, API REST y pruebas unitarias

**Asignatura:** Automatización de Infraestructura Digital I · **Grupo:** 3IRI2V

**Equipo:** Acevedo Medina Juan José · Araiza Obispo Ehulises Giovanny · Bello Guerrero Leslye Alejandra · Conde Gómez Génesis Alejandra

## 1. Objetivo
Organizar la información de los dispositivos de nuestras topologías de GNS3 en un formato estructurado (JSON), programar funciones en Python para leerla, consultarla y validarla, comprobarlas con pruebas unitarias (`unittest`) y diseñar la API REST que administrará esos dispositivos en el proyecto integrador.

## 2. Datos utilizados
Los dispositivos se tomaron de las topologías construidas en las prácticas 2, 5 y 6. Además de los campos obligatorios (id, nombre, tipo, IP y estado) se agregaron `modelo` y `funcion` para describir el papel de cada equipo en la topología.

| ID | Nombre | Tipo | Dirección IP | Estado | Función |
|----|--------|------|--------------|--------|---------|
| 1 | R1 | Router | 192.168.122.20 | Activo | Router principal; administración por Gi0/0 |
| 2 | R2 | Router | 172.16.12.2 | Activo | Extremo del enlace punto a punto con R1 |
| 3 | S1 | Switch Multicapa | 10.1.1.3 | Activo | Switch de la topología OSPF |
| 4 | NetworkAutomation-1 | Contenedor Docker | 192.168.122.26 | Activo | Ejecuta los scripts de Python |
| 5 | PC1 | PC (VPCS) | 192.168.50.2 | Activo | Host de la LAN 50 (DHCP) |
| 6 | PC-A | PC (VPCS) | 192.168.60.10 | Activo | Host del segmento LAN A |
| 7 | PC-B | PC (VPCS) | 192.168.70.10 | Inactivo | Host del segmento LAN B |

El archivo completo está en [`data/dispositivos.json`](../../data/dispositivos.json): un arreglo con un objeto por dispositivo. Se verificó que es JSON válido (`python -m json.tool data/dispositivos.json`) y que ningún ID se repite (prueba `test_json_del_proyecto`).

## 3. Formatos JSON, YAML y XML
Se representó el router R1 en los tres formatos (carpeta [`formatos-datos/`](formatos-datos/)).

| Formato | Características | Ventajas | Desventajas |
|---------|-----------------|----------|-------------|
| **JSON** | Objetos `{}` con pares clave-valor y arreglos `[]`; tipos número, texto, booleano y null. | Ligero, lo entienden de forma nativa Python (`json`) y cualquier API web; es el estándar de las API REST. | No admite comentarios; muchas comillas y llaves. |
| **YAML** | Usa sangría en lugar de llaves; listas con `-`. | El más fácil de leer y escribir a mano; muy usado en Ansible y archivos de configuración. | Un error de sangría rompe el archivo; necesita una biblioteca externa (PyYAML). |
| **XML** | Etiquetas de apertura y cierre, admite atributos y esquemas (XSD). | Muy estricto y validable; lo usan NETCONF y muchos equipos de red. | Es el más extenso y el más lento de leer para una persona. |

**Conclusión:** para el proyecto usaremos **JSON**, porque es el formato que intercambian las API REST (Flask lo devuelve con `jsonify`) y Python lo maneja sin instalar nada. YAML sería útil para archivos de configuración e inventarios de Ansible.

## 4. Funciones desarrolladas (`src/gestion_datos.py`)

| Función | Recibe | Proceso | Devuelve |
|---------|--------|---------|----------|
| `cargar_dispositivos(ruta)` | Ruta del archivo JSON (texto o `Path`). | Abre el archivo en UTF-8 y lo convierte con `json.load`. | Lista de diccionarios. Si el archivo no existe lanza `FileNotFoundError`. |
| `buscar_dispositivo(dispositivos, identificador)` | Lista de dispositivos y un ID. | Recorre la lista comparando el campo `id`. | El diccionario encontrado o `None`. |
| `validar_dispositivo(dispositivo)` | Un diccionario. | Revisa que `nombre`, `tipo`, `ip` y `estado` existan, sean texto y no estén vacíos; además que la IP sea IPv4 válida (`ipaddress`) y que el estado sea `Activo` o `Inactivo`. | `True` o `False`. |
| `ids_unicos(dispositivos)` | Lista de dispositivos. | Compara cuántos IDs hay contra cuántos IDs distintos hay (`set`). | `True` si no hay IDs repetidos. |

`src/prueba_gestion.py` carga el JSON real, busca el dispositivo con ID 1 y valida todos los registros:

```
Dispositivos cargados: 7
IDs únicos: True
Dispositivo con ID 1: {'id': 1, 'nombre': 'R1', 'tipo': 'Router', 'ip': '192.168.122.20', ...}
```

## 5. Pruebas unitarias (`tests/test_gestion_datos.py`)
Una prueba unitaria revisa una función por separado comparando el resultado obtenido contra el esperado. Se usó `unittest` (biblioteca estándar) con `assertEqual`, `assertTrue`, `assertFalse`, `assertIsNone` y `assertRaises`. La prueba de carga usa un archivo temporal (`tempfile`) para no modificar `dispositivos.json`.

| # | Prueba | Qué comprueba |
|---|--------|---------------|
| 1 | `test_buscar_dispositivo_existente` | Encuentra el dispositivo con ID 1. |
| 2 | `test_buscar_dispositivo_inexistente` | Devuelve `None` con un ID que no existe. |
| 3 | `test_validar_dispositivo_correcto` | Acepta un dispositivo completo. |
| 4 | `test_validar_dispositivo_incompleto` | Rechaza un dispositivo sin `estado`. |
| 5 | `test_cargar_dispositivos` | Lee correctamente un JSON temporal. |
| 6 | `test_validar_nombre_vacio` | Rechaza un nombre vacío o con solo espacios. |
| 7 | `test_validar_ip_vacia` | Rechaza un dispositivo sin IP. |
| 8 | `test_validar_campo_tipo_incorrecto` | Rechaza un campo obligatorio que no es texto. |
| 9 | `test_validar_ip_formato_invalido` | Rechaza `192.168.300.1`. |
| 10 | `test_validar_estado_desconocido` | Rechaza un estado distinto de Activo/Inactivo. |
| 11 | `test_buscar_en_lista_vacia` | La búsqueda en una lista vacía devuelve `None`. |
| 12 | `test_ids_repetidos` | Detecta IDs duplicados. |
| 13 | `test_cargar_archivo_inexistente` | Lanza `FileNotFoundError` si el archivo no existe. |
| 14 | `test_json_del_proyecto` | El `dispositivos.json` real tiene IDs únicos y todos sus registros son válidos. |

## 6. Comandos utilizados
Desde la carpeta principal del repositorio:

```
python -m json.tool data/dispositivos.json
python src/prueba_gestion.py
python -m unittest discover -s tests -v
```

## 7. Resultados

```
test_buscar_dispositivo_existente ... ok
test_buscar_dispositivo_inexistente ... ok
test_buscar_en_lista_vacia ... ok
test_cargar_archivo_inexistente ... ok
test_cargar_dispositivos ... ok
test_ids_repetidos ... ok
test_json_del_proyecto ... ok
test_validar_campo_tipo_incorrecto ... ok
test_validar_dispositivo_correcto ... ok
test_validar_dispositivo_incompleto ... ok
test_validar_estado_desconocido ... ok
test_validar_ip_formato_invalido ... ok
test_validar_ip_vacia ... ok
test_validar_nombre_vacio ... ok
----------------------------------------------------------------------
Ran 14 tests

OK
```

Las 14 pruebas terminaron correctamente. La salida completa está en [`evidencias/`](evidencias/).

![Pruebas unitarias](evidencias/01-pruebas-unitarias.png)

![Prueba de gestión](evidencias/02-prueba-gestion.png)

**Problema encontrado:** con la función base del ejemplo, 2 de las 14 pruebas fallaban (`test_validar_ip_formato_invalido` y `test_validar_estado_desconocido`), porque solo revisaba que los campos fueran texto no vacío y aceptaba `192.168.300.1` o un estado como `Encendido`. No se cambiaron las pruebas: se corrigió la función agregando la validación de IPv4 con el módulo `ipaddress` y la lista de estados permitidos; después pasaron las 14.

## 8. Conceptos fundamentales de API REST

- **API:** conjunto de reglas que permite que dos programas se comuniquen sin conocer cómo funciona el otro por dentro.
- **Función en un sistema:** separa el cliente (script, página web, app) de los datos y la lógica; el cliente solo pide y recibe información por una interfaz definida.
- **REST** (*Representational State Transfer*): estilo de arquitectura para APIs web que usa HTTP, trata la información como recursos con una URL y no guarda estado entre solicitudes.
- **Recurso:** la información que se administra; en nuestro caso los dispositivos de red (`/api/dispositivos`).
- **Endpoint:** la combinación de URL y método HTTP que atiende una operación, por ejemplo `GET /api/dispositivos/1`.
- **HTTP:** protocolo de solicitud-respuesta con el que se comunican cliente y servidor en la web.
- **Solicitud vs. respuesta:** la solicitud la envía el cliente (método, URL, encabezados y a veces un cuerpo JSON); la respuesta la devuelve el servidor (código de estado, encabezados y el cuerpo con los datos o el error).
- **Métodos:** GET consulta, POST crea, PUT actualiza y DELETE elimina.
- **Códigos de estado:** números de tres dígitos que indican el resultado: 2xx éxito (200 OK, 201 Created, 204 No Content), 4xx error del cliente (400 Bad Request, 404 Not Found, 409 Conflict) y 5xx error del servidor (500).

| Método HTTP | Operación | Aplicación en el proyecto |
|-------------|-----------|---------------------------|
| GET | Consultar | Obtener la lista de dispositivos o uno por ID. |
| POST | Crear | Registrar un dispositivo nuevo. |
| PUT | Actualizar | Modificar la información de un dispositivo (por ejemplo, su estado). |
| DELETE | Eliminar | Eliminar un dispositivo del inventario. |

## 9. Endpoints propuestos
Recurso principal: `/api/dispositivos`. Todas las respuestas serán JSON. La implementación con Flask se hará en la práctica 9-10.

| Método | Endpoint | Recibe | Operación | Respuesta esperada | Códigos HTTP |
|--------|----------|--------|-----------|--------------------|--------------|
| GET | `/api/dispositivos` | Nada | Lee `dispositivos.json` con `cargar_dispositivos`. | Arreglo con todos los dispositivos. | 200 |
| GET | `/api/dispositivos/<id>` | ID en la URL | Busca con `buscar_dispositivo`. | Objeto del dispositivo. | 200 · 404 si no existe |
| POST | `/api/dispositivos` | JSON con nombre, tipo, ip y estado | Valida con `validar_dispositivo`, asigna el siguiente ID y lo guarda. | Dispositivo creado con su ID. | 201 · 400 si los datos no son válidos · 409 si la IP ya está registrada |
| PUT | `/api/dispositivos/<id>` | ID en la URL y JSON con los datos nuevos | Busca el dispositivo, valida los datos y lo reemplaza. | Dispositivo actualizado. | 200 · 400 · 404 |
| DELETE | `/api/dispositivos/<id>` | ID en la URL | Busca y elimina el dispositivo del archivo. | Mensaje de confirmación (o sin cuerpo). | 200 / 204 · 404 |

Ejemplo de solicitud POST:

```json
POST /api/dispositivos
{ "nombre": "R3", "tipo": "Router", "ip": "192.168.60.1", "estado": "Activo" }
```

Respuesta `201 Created`:

```json
{ "id": 8, "nombre": "R3", "tipo": "Router", "ip": "192.168.60.1", "estado": "Activo" }
```

## 10. Conclusiones del equipo
- **Datos estructurados:** al tener los dispositivos en un solo archivo con los mismos campos, cualquier script o API puede leerlos sin volver a escribir la información a mano, y se evitan errores como IDs repetidos o IPs mal escritas.
- **Ventajas de JSON:** es ligero, legible, lo maneja Python con la biblioteca estándar y es el formato que usan las API REST, así que los mismos datos sirven para los scripts y para la futura API.
- **API vs. API REST:** una API es cualquier interfaz entre programas; una API REST sigue reglas concretas: recursos identificados por URL, métodos HTTP para cada operación, códigos de estado y comunicación sin estado.
- **Utilidad de las pruebas unitarias:** comprueban cada función por separado y en segundos; si después se modifica el código, volver a correrlas muestra de inmediato si algo se rompió.
- **Problemas encontrados:** la validación base aceptaba IPs con formato incorrecto y estados no válidos; dos pruebas lo detectaron y se corrigió la función, no la prueba. También hubo que ejecutar las pruebas desde la carpeta principal para que funcionara el `import` de `src.gestion_datos`.
- **Probar antes de integrar:** si las funciones de lectura y validación ya están probadas, cuando se construya la API con Flask cualquier error se buscará en la capa nueva y no en la base, lo que ahorra tiempo de depuración.

## Bibliografía
- Python Software Foundation. (2026). *json — JSON encoder and decoder*. https://docs.python.org/3/library/json.html
- Python Software Foundation. (2026). *unittest — Unit testing framework*. https://docs.python.org/3/library/unittest.html
- Python Software Foundation. (2026). *ipaddress — IPv4/IPv6 manipulation library*. https://docs.python.org/3/library/ipaddress.html
- Fielding, R. T. (2000). *Architectural Styles and the Design of Network-based Software Architectures* (Tesis doctoral). University of California, Irvine.
- MDN Web Docs. *HTTP response status codes*. https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
- Edelman, J., Lowe, S. S. y Oswalt, M. (2018). *Network Programmability and Automation*. O'Reilly Media.
