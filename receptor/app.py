import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from receptor import transmision, enlace, presentacion

# Nota: el receptor oficial del laboratorio es el de Node.js (receptor_js/).
# Este receptor en Python se conserva como referencia de la arquitectura y es el
# que reutiliza el banco de pruebas offline de pruebas/experimentos.py.


def texto_a_bits(texto):
    return [int(caracter) for caracter in texto]


def procesar_trama(trama):
    algoritmo, _, cadena_bits = trama.partition("|")
    bits_recibidos = texto_a_bits(cadena_bits)
    bits_datos, estado, posiciones = enlace.verificar_detallado(bits_recibidos, algoritmo)

    print("-" * 50)
    print("Algoritmo:            ", algoritmo)
    print("Trama recibida:       ", cadena_bits)

    if estado == "error_detectado":
        print("Estado de integridad:  ERROR DETECTADO")
        print("Resultado:             se descarta la trama")
        return

    if estado == "corregido":
        print("Estado de integridad:  ERROR CORREGIDO")
        print("Posiciones corregidas:", posiciones)
    else:
        print("Estado de integridad:  SIN ERRORES")

    print("Mensaje recibido:     ", presentacion.decodificar(bits_datos))


def main():
    puerto = int(input("Puerto para escuchar: "))
    transmision.escuchar(puerto, procesar_trama)


main()
