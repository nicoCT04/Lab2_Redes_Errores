import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from receptor import transmision, enlace, presentacion


def texto_a_bits(texto):
    return [int(caracter) for caracter in texto]


def procesar_trama(trama):
    algoritmo, _, cadena_bits = trama.partition("|")
    bits_recibidos = texto_a_bits(cadena_bits)
    bits_datos, estado = enlace.verificar_y_corregir(bits_recibidos)
    mensaje = presentacion.decodificar(bits_datos)

    print("-" * 40)
    print("Algoritmo:           ", algoritmo)
    print("Estado de integridad:", estado)
    print("Mensaje recibido:    ", mensaje)


def main():
    puerto = int(input("Puerto para escuchar: "))
    transmision.escuchar(puerto, procesar_trama)


main()