import sys
import os

#Es para que encuentre los imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from emisor import presentacion, enlace, ruido, transmision

HOST = "localhost"
ALGORITMO = "HAMMING"


def bits_a_texto(bits):
    return "".join(str(bit) for bit in bits)


def main():
    mensaje = input("Mensaje a enviar: ")
    probabilidad_error = float(input("Probabilidad de error por bit (ej. 0.01): "))
    puerto = int(input("Puerto del receptor: "))

    bits_originales = presentacion.codificar(mensaje)
    trama_codificada = enlace.calcular_integridad(bits_originales)
    trama_con_ruido = ruido.aplicar_ruido(trama_codificada, probabilidad_error)

    print("Bits originales:  ", bits_a_texto(bits_originales))
    print("Trama codificada: ", bits_a_texto(trama_codificada))
    print("Trama con ruido:  ", bits_a_texto(trama_con_ruido))

    mensaje_final = ALGORITMO + "|" + bits_a_texto(trama_con_ruido)
    try:
        transmision.enviar(mensaje_final, HOST, puerto)
        print("Enviado al receptor.")
    except ConnectionRefusedError:
        print("No hay receptor escuchando en el puerto", puerto)


main()