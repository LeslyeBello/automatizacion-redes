"""Práctica 6 - Topología 2: red LAN (router, switch y PC).

Se conecta al router, configura la interfaz que funciona como puerta de
enlace de la LAN, crea un pool DHCP para la PC y consulta la configuración.
"""
from conexion import pedir_datos, conectar, enviar, consultar, cerrar

IP_ROUTER = "192.168.122.20"
HOSTNAME = "R1-GATEWAY"
INTERFAZ = "GigabitEthernet0/1"
GATEWAY = "192.168.50.1"
RED = "192.168.50.0"
MASCARA = "255.255.255.0"


def main():
    ip, usuario, clave, secreto = pedir_datos(IP_ROUTER)
    tn = conectar(ip, usuario, clave, secreto)

    print(f"[+] Configurando puerta de enlace {GATEWAY}/24 en {INTERFAZ} ...")
    enviar(tn, [
        "configure terminal",
        f"hostname {HOSTNAME}",
        f"interface {INTERFAZ}",
        "description Puerta de enlace LAN 50",
        f"ip address {GATEWAY} {MASCARA}",
        "no shutdown",
        "exit",
        f"ip dhcp excluded-address {GATEWAY}",
        "ip dhcp pool LAN50",
        f"network {RED} {MASCARA}",
        f"default-router {GATEWAY}",
        "dns-server 8.8.8.8",
        "end",
        "write memory",
    ], pausa=1)

    print(f"\n===== show running-config interface {INTERFAZ} =====")
    print(consultar(tn, f"show running-config interface {INTERFAZ}"))
    print("===== show ip dhcp pool =====")
    print(consultar(tn, "show ip dhcp pool"))

    cerrar(tn)


if __name__ == "__main__":
    main()
