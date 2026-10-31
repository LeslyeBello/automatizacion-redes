# Práctica 05 — Mi primer script en Python para la automatización de redes

**Asignatura:** Automatización de Infraestructura Digital I
**Fecha:** 26/Octubre/2026
**Equipo:** Leslye Alejandra Bello Guerrero, Juan José Acevedo Medina, Génesis Alejandra Conde Gómez y Ehulises Giovanny Araiza Obispo
**Grupo:** 3IRI2V

> Las partes marcadas como _[PENDIENTE]_ se completan con los resultados reales del laboratorio. No se marca ninguna prueba como exitosa si no se ejecutó.

---

## 1. Objetivo

Preparar un entorno de red en GNS3 para la automatización y ejecutar un script en Python que se conecte por Telnet a un router Cisco IOSv (R1). El script configura interfaces loopback y el protocolo OSPF. Después se verifican los cambios y se documenta el proceso en GitHub.

## 2. Relación con las prácticas anteriores

| Práctica | Aporte al proyecto integrador |
|---|---|
| 1–2 | Preparación del entorno de trabajo y del repositorio `automatizacion-redes`. |
| 3 | Construcción de la infraestructura simulada en GNS3. |
| 4 | Representación de dispositivos con Python (`src/dispositivos.py`) e investigación de recursos técnicos. |
| **5** | **Primera interacción automatizada:** el programa deja de solo *representar* dispositivos y empieza a *enviarles configuraciones* y a comprobar el resultado. |

## 3. Topología y direccionamiento

**Proyecto GNS3:** `MiPrimerScript`

**Dispositivos:** Network Automation Container (NAC), Ethernet switch, NAT Cloud, switch Cisco IOSvL2 y router Cisco IOSv (R1).

![Topología GNS3](evidencias/01-topologia.png)

| Dispositivo | Interfaz | Dirección IP | Máscara | Origen |
|---|---|---|---|---|
| NAT Cloud | — | 192.168.122.1 (gateway/DHCP) | 255.255.255.0 | Automático |
| NAC | eth0 | _[PENDIENTE: IP asignada por DHCP]_ | 255.255.255.0 | DHCP |
| R1 | Gi0/0 | 192.168.122.70 | 255.255.255.0 | Manual |
| R1 | Loopback0 | 1.1.1.1 | 255.255.255.255 | Script |
| R1 | Loopback1 | 2.2.2.2 | 255.255.255.255 | Script |

## 4. Preparación del entorno

### 4.1 DHCP en el NAC
Se descomentaron estas líneas en `/etc/network/interfaces` y se reinició el contenedor:

```
auto eth0
iface eth0 inet dhcp
```

![IP del NAC](evidencias/02-ip-nac.png)

### 4.2 Configuración base de R1

```
configure terminal
hostname R1
interface g0/0
 ip address 192.168.122.70 255.255.255.0
 no shutdown
 exit
username <usuario> password <contraseña>
line vty 0 4
 login local
 transport input all
 exit
enable password <contraseña>
end
write
```

> Las credenciales reales del laboratorio no se publican en este repositorio.

![Ping NAC → R1](evidencias/03-ping-r1.png)
![Telnet manual](evidencias/04-telnet-manual.png)

## 5. Versión de Python

```
# python3 --version
[PENDIENTE: pegar la salida]
```

`telnetlib` se retiró de la biblioteca estándar en Python 3.13. Si el NAC tiene 3.13 o posterior, el script muestra un mensaje de error en lugar de fallar con una excepción (ver *Problemas y soluciones*).

## 6. Explicación del script (`src/automatizacion_telnet.py`)

| Bloque | Qué hace |
|---|---|
| `import getpass`, `import telnetlib` | `getpass` pide contraseñas sin mostrarlas en pantalla; `telnetlib` abre la sesión Telnet. |
| `HOST = "192.168.122.70"` | Dirección de R1 a la que se conecta el NAC. |
| `input()` / `getpass.getpass()` | Pide el usuario, la contraseña VTY y la de enable al ejecutar, así no quedan escritas en el código. |
| `tn.read_until(b"Username: ")` | Espera el prompt de IOS antes de enviar el usuario (en Linux sería `login:`). |
| `tn.write(b"enable\n")` | Entra a modo privilegiado (reemplaza al `ls` del ejemplo original, que no existe en IOS). |
| `interface loopback 0/1` | Crea Lo0 (1.1.1.1/32) y Lo1 (2.2.2.2/32). |
| `router ospf 1` + `network 0.0.0.0 255.255.255.255 area 0` | Activa OSPF en **todas** las interfaces: la wildcard 255.255.255.255 coincide con cualquier IP. |
| `tn.read_all()` | Al cerrar la sesión con `exit`, imprime todo lo que respondió el router. |

Ejecución:

```
# python3 automatizacion_telnet.py
```

## 7. Tabla de pruebas

| # | Prueba | Comando | Resultado esperado | Resultado obtenido | ¿Éxito? |
|---|---|---|---|---|---|
| 1 | NAC obtiene IP por DHCP | `ifconfig` | IP en 192.168.122.0/24 | _[PENDIENTE]_ | _[ ]_ |
| 2 | NAC con Internet | `ping www.google.com` | Respuestas ICMP | _[PENDIENTE]_ | _[ ]_ |
| 3 | Conectividad NAC → R1 | `ping 192.168.122.70` | Respuestas ICMP | _[PENDIENTE]_ | _[ ]_ |
| 4 | Telnet manual | `telnet 192.168.122.70` | Prompt `R1>` | _[PENDIENTE]_ | _[ ]_ |
| 5 | Ejecución del script | `python3 automatizacion_telnet.py` | Sesión sin errores; `debug telnet` en R1 la muestra | _[PENDIENTE]_ | _[ ]_ |
| 6 | Loopbacks creadas | `show ip interface brief` | Lo0 1.1.1.1 y Lo1 2.2.2.2 up/up | _[PENDIENTE]_ | _[ ]_ |
| 7 | OSPF configurado | `show running-config \| section ospf` / `show ip protocols` | `router ospf 1`, `network 0.0.0.0 255.255.255.255 area 0` | _[PENDIENTE]_ | _[ ]_ |
| 8 | Interfaces en OSPF | `show ip ospf interface brief` | Gi0/0, Lo0, Lo1 en área 0 | _[PENDIENTE]_ | _[ ]_ |

![Debug telnet en R1](evidencias/05-debug-telnet.png)
![Ejecución del script](evidencias/06-ejecucion-script.png)
![Loopbacks](evidencias/07-show-ip-int-brief.png)
![OSPF](evidencias/08-ospf.png)

### Resumen de cambios en R1 (paso 32)

```
interface Loopback0
 ip address 1.1.1.1 255.255.255.255
interface Loopback1
 ip address 2.2.2.2 255.255.255.255
router ospf 1
 network 0.0.0.0 255.255.255.255 area 0
```

## 8. Problemas y soluciones

| Problema | Causa | Solución |
|---|---|---|
| El NAC solo tenía IPv6 | DHCP comentado en `/etc/network/interfaces` | Descomentar `auto eth0` / `iface eth0 inet dhcp` y reiniciar el NAC. |
| Telnet a R1 rechazado | Las líneas VTY no tenían login configurado | `username …`, `line vty 0 4`, `login local`, `transport input all`. |
| El script se quedaba esperando `login:` | IOS pide `Username:` | Cambiar `read_until(b"login: ")` por `read_until(b"Username: ")`. |
| `ls` no existe en IOS | El ejemplo oficial es para Linux | Reemplazar por `enable`. |
| _[Posible] `ModuleNotFoundError: telnetlib`_ | Python ≥ 3.13 | _[PENDIENTE: documentar versión, error y solución si ocurrió]_ |
| _[Agregar otros que hayan ocurrido]_ | | |

## 9. Conclusiones individuales

**Leslye Alejandra Bello Guerrero:** _[PENDIENTE]_

**Juan José Acevedo Medina:** _[PENDIENTE]_

**Génesis Alejandra Conde Gómez:**

_[PENDIENTE]_

**Ehulises Giovanny Araiza Obispo:** _[PENDIENTE]_

## 10. Bibliografía

- Python Software Foundation. *telnetlib — Telnet client*. Python 3.12 Documentation. https://docs.python.org/3.12/library/telnetlib.html
- Python Software Foundation. *PEP 594 – Removing dead batteries from the standard library*. https://peps.python.org/pep-0594/
- GNS3 Technologies. *Network Automation appliance*. https://gns3.com/marketplace/appliances/network-automation
- Cisco Systems. *IP Routing: OSPF Configuration Guide, Cisco IOS*. https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_ospf/configuration/xe-16/iro-xe-16-book.html
