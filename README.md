# Proyecto Integrador: Automatización de Infraestructura de Red

## Avance del proyecto integrador

### Práctica 1. Preparación de la estación de automatización de redes

**Estado:** Completada.

Se preparó el entorno de trabajo para desarrollar las prácticas relacionadas con la automatización de redes.

### Práctica 2. Construcción de la red simulada en GNS3

**Estado:** Completada.

Se construyeron y verificaron las siguientes configuraciones de red:

- Topología básica PC-Switch-PC.
- Topología con dos routers y un switch multicapa.
- Asignación de direccionamiento IP.
- Verificación de conectividad entre dispositivos.
- Configuración del protocolo OSPF.
- Verificación de las tablas de enrutamiento.

### Práctica 3. Primer programa de Python para representar información de dispositivos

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

### Práctica 4. Exploración de comunidades, documentación y recursos de colaboración

**Estado:** completado.

Se inició la búsqueda y evaluación de recursos técnicos para resolver dudas de programación y redes. Se consultó la documentación oficial de Python y se organizaron los recursos en la carpeta `docs/practica-04/`.

También se investigarán recursos relacionados con GNS3 y Netmiko, así como comunidades de colaboración para encontrar soluciones a problemas técnicos.

**Siguiente paso:** Completar la documentación de redes y comunidades, evaluar la confiabilidad de los recursos consultados, organizar las evidencias y actualizar los archivos de la práctica.

### Práctica 5. Mi primer script en Python para la automatización de redes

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

## Estructura de la documentación

La documentación de la Práctica 4 se encuentra en la carpeta `docs/practica-04/` e incluye los siguientes archivos:

- `README.md`: propósito, recursos consultados, evaluación de confiabilidad y conclusiones.
- `recursos-python.md`: documentación y recursos relacionados con Python.
- `recursos-redes.md`: documentación técnica de redes, GNS3 y Netmiko.
- `comunidades-colaboracion.md`: comunidades y recursos para resolver dudas técnicas.
- `evidencias/`: capturas de pantalla de las actividades realizadas.