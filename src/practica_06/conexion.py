"""Utilidades de conexión Telnet compartidas por los scripts de la Práctica 6.

telnetlib se retiró de la biblioteca estándar en Python 3.13. Si no se puede
importar, se usa el paquete de reemplazo:  pip install telnetlib-313-and-up
"""
import getpass
import sys
import time

try:
    import telnetlib
except ModuleNotFoundError:
    sys.exit("No se encontró telnetlib. Instálalo con: pip install telnetlib-313-and-up")

PUERTO = 23
ESPERA = 5  # segundos máximos para esperar cada prompt


def pedir_datos(ip_por_defecto):
    """Pide la IP del router y las credenciales sin dejarlas escritas en el código."""
    ip = input(f"IP del router [{ip_por_defecto}]: ").strip() or ip_por_defecto
    usuario = input("Usuario: ").strip()
    clave = getpass.getpass("Contraseña: ")
    secreto = getpass.getpass("Contraseña de enable (Enter si es la misma): ") or clave
    return ip, usuario, clave, secreto


def conectar(ip, usuario, clave, secreto):
    """Abre la sesión Telnet, inicia sesión y entra a modo privilegiado."""
    print(f"\n[+] Conectando a {ip}:{PUERTO} ...")
    tn = telnetlib.Telnet(ip, PUERTO, timeout=10)
    tn.read_until(b"Username: ", ESPERA)
    tn.write(usuario.encode() + b"\n")
    tn.read_until(b"Password: ", ESPERA)
    tn.write(clave.encode() + b"\n")

    indice, _, _ = tn.expect([rb">", rb"#"], ESPERA)
    if indice == -1:
        tn.close()
        sys.exit("[!] No se pudo iniciar sesión. Revisa usuario y contraseña.")
    if indice == 0:  # quedó en modo usuario
        tn.write(b"enable\n")
        tn.read_until(b"Password: ", ESPERA)
        tn.write(secreto.encode() + b"\n")
    tn.write(b"terminal length 0\n")  # evita el --More-- en salidas largas
    time.sleep(1)
    tn.read_very_eager()
    print("[+] Sesión iniciada en modo privilegiado.")
    return tn


def enviar(tn, comandos, pausa=0.5):
    """Envía una lista de comandos uno por uno."""
    for cmd in comandos:
        tn.write(cmd.encode() + b"\n")
        time.sleep(pausa)


def consultar(tn, comando):
    """Ejecuta un comando show y regresa su salida como texto."""
    tn.read_very_eager()
    tn.write(comando.encode() + b"\n")
    time.sleep(2)
    return tn.read_very_eager().decode("utf-8", errors="ignore")


def cerrar(tn):
    tn.write(b"exit\n")
    tn.close()
    print("[+] Conexión cerrada.")
