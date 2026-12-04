# Práctica 6 — Más scripts en Python para la automatización de redes

**Asignatura:** Automatización de Infraestructura Digital I · **Grupo:** 3IRI2V

**Equipo:** Acevedo Medina Juan José · Araiza Obispo Ehulises Giovanny · Bello Guerrero Leslye Alejandra · Conde Gómez Génesis Alejandra

## Objetivo
Comprobar que un mismo enfoque de automatización con Python y Telnet sirve para configurar y consultar dispositivos en tres escenarios de red distintos construidos en GNS3, reduciendo el trabajo manual y haciendo las configuraciones repetibles.

## Topologías

| # | Escenario | Dispositivos | Direccionamiento | Script |
|---|-----------|--------------|------------------|--------|
| 1 | Enlace punto a punto | R1, R2 (Cisco IOSv), switch de administración, NAT, NetworkAutomation | R1 Gi0/1 172.16.12.1/30 ↔ R2 Gi0/1 172.16.12.2/30 | `topologia_1_routers.py` |
| 2 | Red LAN | R1, Switch LAN, PC1, switch de administración, NAT, NetworkAutomation | Gateway Gi0/1 192.168.50.1/24, pool DHCP `LAN50` para PC1 | `topologia_2_lan.py` |
| 3 | Dos redes | R1, SwitchA + PC-A, SwitchB + PC-B, switch de administración, NAT, NetworkAutomation | Gi0/1 192.168.60.1/24 (LAN A), Gi0/2 192.168.70.1/24 (LAN B) | `topologia_3_dos_redes.py` |

En las tres topologías la administración se hace por **Gi0/0 = 192.168.122.20/24** (red del nodo NAT de GNS3, 192.168.122.0/24). Si su red NAT usa otro segmento, cambien la IP en el script o escríbanla cuando el programa la pida.

## Scripts

Los tres scripts usan el módulo común `conexion.py`, que:
1. Pide la IP del router y las credenciales (la contraseña se captura con `getpass`, no queda escrita en el código).
2. Abre la sesión Telnet, inicia sesión y entra a modo privilegiado.
3. Envía los comandos de configuración y ejecuta los `show` de verificación.
4. Cierra la conexión.

| Script | Qué hace |
|--------|----------|
| `topologia_1_routers.py` | Renombra el router a `R1-ENLACE`, configura Gi0/1 con 172.16.12.1/30 hacia R2 y muestra `show ip interface brief` y `show interfaces description`. |
| `topologia_2_lan.py` | Renombra a `R1-GATEWAY`, configura Gi0/1 como puerta de enlace 192.168.50.1/24, crea el pool DHCP `LAN50` y muestra la configuración de la interfaz y del pool. |
| `topologia_3_dos_redes.py` | Renombra a `R1-DOSREDES`, configura Gi0/1 (192.168.60.1/24) y Gi0/2 (192.168.70.1/24) y muestra las interfaces y `show ip route connected`. |

## Procedimiento de ejecución

1. Iniciar la topología en GNS3 y aplicar en R1 la configuración base de acceso remoto (en el laboratorio el usuario se creó sin contraseña; en una red real usar `secret`):
   ```
   enable
   configure terminal
   hostname R1
   interface GigabitEthernet0/0
    ip address 192.168.122.20 255.255.255.0
    no shutdown
   exit
   line vty 0 4
    login local
    transport input telnet
   exit
   username admin privilege 15 nopassword
   end
   write memory
   ```
2. Desde el contenedor NetworkAutomation, comprobar conectividad: `ping 192.168.122.20`.
3. Si se usa Python 3.13 o superior, instalar el reemplazo de telnetlib:
   `pip install telnetlib-313-and-up`
4. Ejecutar el script de la topología:
   ```
   python src/practica_06/topologia_1_routers.py
   ```
5. Verificar en la consola del router con los mismos `show` que imprime el script.

## Evidencias

Las capturas están organizadas por topología:

- `evidencias/topologia-1/` — diseño, IP del NAC, configuración base, ejecución y verificación (ping R1 → R2)
- `evidencias/topologia-2/` — diseño, IP del NAC, configuración base, ejecución y PC1 recibiendo IP por DHCP
- `evidencias/topologia-3/` — diseño, IP del NAC, configuración base, ejecución con tabla de rutas y ping PC2 → PC1

## Problemas y soluciones

| Problema | Solución |
|----------|----------|
| GNS3 no conectaba con el controlador (`localhost:3080`, Connection refused). | Se encendió la GNS3 VM en VMware y se apuntó el controlador a `192.168.95.128:80`. |
| NetworkAutomation-1 no tenía IP (`/etc/network/interfaces` todo comentado). | Con *Edit config* se habilitó `iface eth0 inet dhcp` y se reinició el nodo; obtuvo `192.168.122.26`. |
| *Save project as* falló con Permission denied en los archivos del contenedor Docker. | Se creó el proyecto `P06_T1_Routers` y ahí se armaron las tres topologías cambiando los enlaces de R1. |
| Con el usuario sin contraseña, el script espera unos segundos el prompt `Password`. | No afecta el resultado; en producción usar `secret` y SSH. |

## Seguridad
El repositorio no contiene contraseñas: las credenciales se escriben al ejecutar el script. Telnet envía todo en texto plano, por lo que solo se usa en el laboratorio; en una red real se debe usar SSH.
