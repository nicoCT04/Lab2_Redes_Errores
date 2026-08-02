import sys
import os

#Es para que encuentre los imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from emisor import presentacion, enlace, ruido, transmision

HOST = "127.0.0.1"


def bits_a_texto(bits):
    return "".join(str(bit) for bit in bits)


def solicitar_algoritmo():
    print("Algoritmos disponibles:")
    print("  1) HAMMING - correccion de errores, Hamming(7,4)")
    print("  2) CRC32   - deteccion de errores, IEEE 802.3")
    opcion = input("Algoritmo [1/2]: ").strip().upper()
    if opcion in ("2", "CRC32", "CRC-32", "CRC"):
        return "CRC32"
    return "HAMMING"


def main():
    mensaje = input("Mensaje a enviar: ")
    algoritmo = solicitar_algoritmo()
    probabilidad_error = float(input("Probabilidad de error por bit (ej. 0.01): "))
    puerto = int(input("Puerto del receptor: "))

    bits_originales = presentacion.codificar(mensaje)
    trama_codificada = enlace.calcular_integridad(bits_originales, algoritmo)
    trama_con_ruido = ruido.aplicar_ruido(trama_codificada, probabilidad_error)

    alterados = [posicion + 1
                 for posicion, (limpio, sucio) in enumerate(zip(trama_codificada, trama_con_ruido))
                 if limpio != sucio]

    print()
    print("Algoritmo:         ", algoritmo)
    print("Bits originales:   ", bits_a_texto(bits_originales))
    print("Trama codificada:  ", bits_a_texto(trama_codificada))
    print("Trama con ruido:   ", bits_a_texto(trama_con_ruido))
    print("Overhead:          ", len(trama_codificada) - len(bits_originales), "bits de redundancia")
    print("Bits alterados:    ", len(alterados), alterados if alterados else "")

    trama = algoritmo + "|" + bits_a_texto(trama_con_ruido)
    try:
        transmision.enviar(trama, HOST, puerto)
        print("Enviado al receptor.")
    except ConnectionRefusedError:
        print("No hay receptor escuchando en el puerto", puerto)


main()
