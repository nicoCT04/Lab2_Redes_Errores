import socket

HOST = "127.0.0.1"


def escuchar(puerto, al_recibir):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, puerto))
        servidor.listen()
        print("Receptor escuchando en el puerto", puerto)

        while True:
            conexion, _ = servidor.accept()
            with conexion:
                datos = b""
                while True:
                    parte = conexion.recv(1024)
                    if not parte:
                        break
                    datos += parte
                al_recibir(datos.decode("utf-8"))