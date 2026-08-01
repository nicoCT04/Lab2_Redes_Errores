import socket

def enviar(trama, host, puerto):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
        cliente.connect((host, puerto))
        cliente.sendall(trama.encode("utf-8"))