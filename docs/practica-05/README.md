# Práctica 05 — Mi primer script en Python para la automatización de redes

**Asignatura:** Automatización de Infraestructura Digital I
**Fecha:** 26/Octubre/2026
**Equipo:** Leslye Alejandra Bello Guerrero, Juan José Acevedo Medina, Génesis Alejandra Conde Gómez y Ehulises Giovanny Araiza Obispo
**Grupo:** 3IRI2V

---

## 1. Objetivo

Preparar un entorno de red en GNS3 para la automatización y ejecutar un script en Python que se conecta por Telnet a un router Cisco IOSv (R1) y le aplica configuraciones de interfaces loopback y del protocolo OSPF. Después se verificaron los cambios y el proceso quedó documentado en GitHub.

## 2. Relación con las prácticas anteriores

| Práctica | Aporte al proyecto integrador |
|---|---|
| 1 | Preparación de la estación de trabajo y del repositorio `automatizacion-redes`. |
| 2 | Construcción de la red simulada en GNS3 con direccionamiento y OSPF configurados manualmente. |
| 3 | Representación de los dispositivos con Python (`src/dispositivos.py`). |
| 4 | Investigación de recursos técnicos (Python, GNS3, Netmiko) y comunidades. |
| **5** | **Primera interacción automatizada:** el programa deja de solo *representar* dispositivos y empieza a *enviarles configuraciones* y comprobar el resultado. |

## 3. Entorno utilizado

| Componente | Versión |
|---|---|
| GNS3 (GUI y GNS3 VM) | 3.1.0a7 |
| Hipervisor de la GNS3 VM | VMware Workstation Pro |
| Network Automation Container (NAC) | Imagen Docker `adosztal/network_automation` |
| Python en el NAC | **3.8.5** (incluye `telnetlib`) |
| Router | Cisco IOSv 15.6(2)T |

## 4. Topología y direccionamiento

**Proyecto GNS3:** `MiPrimerScript`

![Topología GNS3](evidencias/01-topologia.png)

| Dispositivo | Interfaz | Dirección IP | Máscara | Origen |
|---|---|---|---|---|
| NAT1 (NAT Cloud) | nat0 | Servidor DHCP de la red 192.168.122.0/24 | 255.255.255.0 | GNS3 |
| NAC | eth0 | 192.168.122.3 | 255.255.255.0 | DHCP |
| R1 | Gi0/0 | 192.168.122.70 | 255.255.255.0 | Manual |
| R1 | Loopback0 | 1.1.1.1 | 255.255.255.255 | Script |
| R1 | Loopback1 | 2.2.2.2 | 255.255.255.255 | Script |

| Enlace | Puerto A | Puerto B |
|---|---|---|
| NAC — Switch1 | eth0 | Ethernet0 |
| NAT1 — Switch1 | nat0 | Ethernet1 |
| Switch1 — R1 | Ethernet2 | Gi0/0 |

> **Cambio respecto a la guía:** en lugar del switch Cisco IOSvL2 se usó el *Ethernet switch* integrado de GNS3, porque no se contaba con la imagen de IOSvL2. Ambos cumplen la misma función de capa 2 en esta topología y el resultado de la práctica no cambia.

## 5. Preparación del entorno

### 5.1 DHCP en el NAC

En `/etc/network/interfaces` se descomentaron las líneas de DHCP y se reinició el contenedor. El NAC obtuvo la IP 192.168.122.3 de la NAT Cloud.

![IP del NAC](evidencias/02-ip-nac.png)

### 5.2 Configuración base de R1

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
write memory
```

> Las credenciales del laboratorio no se publican en el repositorio y están ocultas en las capturas.

![Configuración de R1](evidencias/01b-config-r1.png)

### 5.3 Verificación manual antes de automatizar

![Ping NAC → R1](evidencias/03-ping-r1.png)
![Telnet manual](evidencias/04-telnet-manual.png)

## 6. Explicación del script (`src/automatizacion_telnet.py`)

| Bloque | Qué hace |
|---|---|
| `import getpass`, `import telnetlib` | `getpass` pide las contraseñas sin mostrarlas en pantalla y `telnetlib` abre la sesión Telnet. |
| `try / except ModuleNotFoundError` | Si `telnetlib` no existe (Python 3.13 o posterior), muestra un mensaje claro en lugar de fallar. |
| `HOST = "192.168.122.70"` | Dirección de R1 a la que se conecta el NAC. |
| `input()` / `getpass.getpass()` | Pide el usuario, la contraseña VTY y la de enable al ejecutarse, para que no queden escritas en el código. |
| `tn.read_until(b"Username: ")` | Espera el prompt de IOS antes de enviar el usuario. En Linux el prompt sería `login:`. |
| `tn.write(b"enable\n")` | Entra a modo privilegiado. Reemplaza al `ls` del ejemplo original, que no existe en IOS. |
| `interface loopback 0/1` | Crea Lo0 (1.1.1.1/32) y Lo1 (2.2.2.2/32). |
| `router ospf 1` + `network 0.0.0.0 255.255.255.255 area 0` | Activa OSPF en **todas** las interfaces, porque la wildcard 255.255.255.255 coincide con cualquier IP. |
| `tn.read_all()` | Al cerrar la sesión con `exit`, imprime todo lo que respondió el router. |

Ejecución en el NAC:

```
python3 automatizacion_telnet.py
```

![Debug telnet en R1](evidencias/05-debug-telnet.png)
![Ejecución del script](evidencias/06-ejecucion-script.png)

## 7. Tabla de pruebas

| # | Prueba | Comando | Resultado esperado | Resultado obtenido | ¿Éxito? |
|---|---|---|---|---|---|
| 1 | NAC obtiene IP por DHCP | `ifconfig eth0` | IP en 192.168.122.0/24 | 192.168.122.3/24 | ✅ |
| 2 | Python y telnetlib en el NAC | `python3 --version` | Versión con `telnetlib` | Python 3.8.5, `telnetlib OK` | ✅ |
| 3 | Conectividad NAC → R1 | `ping -c 4 192.168.122.70` | Respuestas ICMP | 4/4 respuestas, 0 % de pérdida | ✅ |
| 4 | Telnet manual | `telnet 192.168.122.70` | Prompt `R1>` | Acceso por vty 0 desde 192.168.122.3 | ✅ |
| 5 | Ejecución del script | `python3 automatizacion_telnet.py` | Sesión sin errores, visible en `debug telnet` | Comandos aplicados; R1 registra `Configured from console by … on vty0 (192.168.122.3)` | ✅ |
| 6 | Loopbacks creadas | `show ip interface brief` | Lo0 1.1.1.1 y Lo1 2.2.2.2 up/up | Ambas up/up | ✅ |
| 7 | OSPF configurado | `show running-config \| section ospf` / `show ip protocols` | `router ospf 1`, `network 0.0.0.0 255.255.255.255 area 0` | Configurado; Router ID 2.2.2.2 | ✅ |
| 8 | Interfaces en OSPF | `show ip ospf interface brief` | Gi0/0, Lo0 y Lo1 en área 0 | Las tres en el área 0 | ✅ |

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

R1 eligió **2.2.2.2** como Router ID de OSPF porque es la dirección IP más alta entre sus interfaces loopback. Gi0/0 aparece en estado `WAIT` porque es el único router OSPF del segmento y todavía no tiene vecinos.

## 8. Problemas y soluciones

| Problema | Causa | Solución |
|---|---|---|
| GNS3 mostraba "Error while connecting to the server — Connection refused". | La GNS3 VM no estaba instalada y la versión de la GUI (3.1.0a6) no coincidía con la de la VM. | Se instaló VMware Workstation, se actualizó GNS3 a 3.1.0a7 y se importó la GNS3 VM 3.1.0a7. |
| La GNS3 VM no traía la imagen del router. | Las imágenes de Cisco no vienen incluidas en GNS3. | Se cargaron `vios-adventerprisek9-m-15.6.2T.qcow2` e `IOSv_startup_config.img` desde el *Image Manager* y se creó la plantilla de IOSv. |
| R1 encendía pero la consola no mostraba nada. | La plantilla no tenía definida la interfaz de disco, así que QEMU no conectaba el disco del IOSv. | Se configuró `hda_disk_interface` y `hdb_disk_interface` como `virtio` y R1 arrancó normalmente. |
| No se tenía la imagen de Cisco IOSvL2. | Imagen no disponible. | Se usó el *Ethernet switch* integrado de GNS3, que cumple la misma función de capa 2. |
| El NAC solo tenía IPv6 al iniciar. | La configuración DHCP de `/etc/network/interfaces` está comentada por defecto. | Se descomentaron `auto eth0` / `iface eth0 inet dhcp` y se reinició el contenedor. |
| Telnet hacia R1 rechazado. | Las líneas VTY no tenían login configurado. | `username …`, `line vty 0 4`, `login local`, `transport input all`. |
| El ejemplo oficial espera `login:` y ejecuta `ls`. | El ejemplo está hecho para Linux. | Se cambió a `read_until(b"Username: ")` y se reemplazó `ls` por `enable`. |

## 9. Conclusiones individuales

**Leslye Alejandra Bello Guerrero:** En las prácticas anteriores configurábamos cada equipo a mano. En esta práctica vimos que un script puede aplicar la misma configuración en segundos y sin errores de escritura. Probar primero el ping y el Telnet manual fue clave, porque así sabíamos que cualquier falla posterior sería del script y no de la red.

**Juan José Acevedo Medina:** Aprendí que `telnetlib` funciona como si una persona escribiera en la consola: espera un texto (`Username:`, `Password:`) y responde. Con `debug telnet` en R1 pudimos ver la negociación de la sesión y confirmar que la conexión venía del NAC (192.168.122.3).

**Génesis Alejandra Conde Gómez:** La práctica dejó claro por qué Telnet solo sirve en un laboratorio aislado: las credenciales viajan sin cifrar. Por eso el script pide las contraseñas al ejecutarse y no se suben al repositorio. El siguiente paso lógico es migrar a SSH con Netmiko, que investigamos en la práctica 4.

**Ehulises Giovanny Araiza Obispo:** En la práctica 3 solo representábamos los routers con listas y diccionarios. Aquí el programa por fin habla con un router real y lo configura. También aprendí a resolver problemas del entorno, como versiones distintas entre GNS3 y la VM o un disco mal configurado en la plantilla del router, que pueden detener la práctica antes de llegar al código.

## 10. Bibliografía

- Python Software Foundation. *telnetlib — Telnet client*. Python 3.12 Documentation. https://docs.python.org/3.12/library/telnetlib.html
- Python Software Foundation. *PEP 594 – Removing dead batteries from the standard library*. https://peps.python.org/pep-0594/
- GNS3 Technologies. *GNS3 Documentation*. https://docs.gns3.com/
- GNS3 Technologies. *Network Automation appliance*. https://gns3.com/marketplace/appliances/network-automation
- Cisco Systems. *IP Routing: OSPF Configuration Guide, Cisco IOS*. https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_ospf/configuration/xe-16/iro-xe-16-book.html
