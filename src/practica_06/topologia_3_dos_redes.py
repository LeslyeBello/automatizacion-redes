"""Práctica 6 - Topología 3: un router que interconecta dos segmentos LAN.

Se conecta al router, configura las dos interfaces LAN (una por segmento)
y muestra las interfaces y la tabla de rutas.
"""
from conexion import pedir_datos, conectar, enviar, consultar, cerrar

IP_ROUTER = "192.168.122.20"
HOSTNAME = "R1-DOSREDES"
SEGMENTOS = [
    # (interfaz, ip, máscara, descripción)
    ("GigabitEthernet0/1", "192.168.60.1", "255.255.255.0", "Segmento LAN A"),
    ("GigabitEthernet0/2", "192.168.70.1", "255.255.255.0", "Segmento LAN B"),
]


def main():
    ip, usuario, clave, secreto = pedir_datos(IP_ROUTER)
    tn = conectar(ip, usuario, clave, secreto)

    comandos = ["configure terminal", f"hostname {HOSTNAME}"]
    for interfaz, ip_lan, mascara, desc in SEGMENTOS:
        print(f"[+] {interfaz} -> {ip_lan}/24 ({desc})")
        comandos += [
            f"interface {interfaz}",
            f"description {desc}",
            f"ip address {ip_lan} {mascara}",
            "no shutdown",
            "exit",
        ]
    comandos += ["end", "write memory"]
    enviar(tn, comandos, pausa=1)

    print("\n===== show ip interface brief =====")
    print(consultar(tn, "show ip interface brief"))
    print("===== show ip route connected =====")
    print(consultar(tn, "show ip route connected"))

    cerrar(tn)


if __name__ == "__main__":
    main()
