"""Práctica 6 - Topología 1: enlace punto a punto entre dos routers (R1 <-> R2).

Se conecta a R1, le asigna nombre, configura la interfaz que va hacia R2
y muestra el estado de las interfaces.
"""
from conexion import pedir_datos, conectar, enviar, consultar, cerrar

IP_R1 = "192.168.122.20"
HOSTNAME = "R1-ENLACE"
INTERFAZ = "GigabitEthernet0/1"
IP_ENLACE = "172.16.12.1"
MASCARA = "255.255.255.252"  # /30, solo dos hosts: R1 y R2


def main():
    ip, usuario, clave, secreto = pedir_datos(IP_R1)
    tn = conectar(ip, usuario, clave, secreto)

    print(f"[+] Configurando {HOSTNAME} y {INTERFAZ} ({IP_ENLACE}/30) ...")
    enviar(tn, [
        "configure terminal",
        f"hostname {HOSTNAME}",
        f"interface {INTERFAZ}",
        "description Enlace punto a punto hacia R2",
        f"ip address {IP_ENLACE} {MASCARA}",
        "no shutdown",
        "end",
        "write memory",
    ], pausa=1)

    print("\n===== show ip interface brief =====")
    print(consultar(tn, "show ip interface brief"))
    print("===== show interfaces description =====")
    print(consultar(tn, "show interfaces description"))

    cerrar(tn)


if __name__ == "__main__":
    main()
