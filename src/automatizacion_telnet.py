"""
Practica 05 - Mi primer script en Python para la automatizacion de redes.
Proyecto integrador: Sistema de automatizacion y gestion de infraestructura de red.

Se conecta via Telnet al router R1 (Cisco IOSv) desde el Network Automation
Container (NAC) en GNS3 y aplica:
  - Loopback 0 -> 1.1.1.1/32
  - Loopback 1 -> 2.2.2.2/32
  - OSPF proceso 1, network 0.0.0.0 255.255.255.255 area 0

ADVERTENCIA: Telnet no cifra credenciales. Usar solo en la topologia aislada
del laboratorio. Las credenciales se piden al ejecutar; no se guardan en el codigo.

Nota: telnetlib se retiro de la biblioteca estandar en Python 3.13.
Funciona en Python 3.12 o anterior (verificar con: python3 --version).
"""

import getpass
import sys

try:
    import telnetlib
except ModuleNotFoundError:
    sys.exit(
        "Error: telnetlib no esta disponible en Python "
        f"{sys.version_info.major}.{sys.version_info.minor}. "
        "Se requiere Python 3.12 o anterior."
    )

HOST = "192.168.122.70"  # Direccion IP de Gi0/0 en R1

user = input("Enter your Telnet username: ")
password = getpass.getpass()
enable_password = getpass.getpass("Enable password: ")

tn = telnetlib.Telnet(HOST)

tn.read_until(b"Username: ")
tn.write(user.encode("ascii") + b"\n")
if password:
    tn.read_until(b"Password: ")
    tn.write(password.encode("ascii") + b"\n")

# Modo privilegiado
tn.write(b"enable\n")
tn.write(enable_password.encode("ascii") + b"\n")

# Configuracion
tn.write(b"configure terminal\n")

# Loopback 0
tn.write(b"interface loopback 0\n")
tn.write(b"ip address 1.1.1.1 255.255.255.255\n")
tn.write(b"exit\n")

# Loopback 1 (paso 32)
tn.write(b"interface loopback 1\n")
tn.write(b"ip address 2.2.2.2 255.255.255.255\n")
tn.write(b"exit\n")

# OSPF (paso 32): anuncia todas las interfaces en el area 0
tn.write(b"router ospf 1\n")
tn.write(b"network 0.0.0.0 255.255.255.255 area 0\n")
tn.write(b"end\n")

# Cerrar sesion
tn.write(b"exit\n")

print(tn.read_all().decode("ascii"))
