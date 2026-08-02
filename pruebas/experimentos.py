import sys
import os
import csv
import random
import string

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from emisor import presentacion as presentacion_emisor
from emisor import enlace as enlace_emisor
from emisor import ruido
from receptor import enlace as enlace_receptor
from receptor import presentacion as presentacion_receptor

ALGORITMOS = ["HAMMING", "CRC32"]
LONGITUDES = [4, 20, 100]
PROBABILIDADES = [0.0, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]
REPETICIONES = 500
SEMILLA = 20250802
ARCHIVO_SALIDA = os.path.join(os.path.dirname(__file__), "resultados.csv")


def mensaje_aleatorio(longitud):
    return "".join(random.choice(string.ascii_letters) for _ in range(longitud))


def simular_envio(mensaje, algoritmo, probabilidad_error):
    """Recorre las capas del emisor, aplica ruido y las capas del receptor."""
    bits = presentacion_emisor.codificar(mensaje)
    trama = enlace_emisor.calcular_integridad(bits, algoritmo)
    recibida = ruido.aplicar_ruido(trama, probabilidad_error)
    bits_datos, estado = enlace_receptor.verificar_y_corregir(recibida, algoritmo)
    return presentacion_receptor.decodificar(bits_datos), estado, len(bits), len(trama)


def correr_experimentos():
    random.seed(SEMILLA)
    filas = []

    print(f"{'algoritmo':<10} {'long':>5} {'prob':>7} {'exito':>8} "
          f"{'silenc.':>8} {'descart.':>9} {'overhead':>9}")
    print("-" * 62)

    for algoritmo in ALGORITMOS:
        for longitud in LONGITUDES:
            for probabilidad in PROBABILIDADES:
                correctos = 0
                fallos_silenciosos = 0
                descartados = 0
                bits_datos = 0
                bits_trama = 0

                for _ in range(REPETICIONES):
                    original = mensaje_aleatorio(longitud)
                    recibido, estado, bits_datos, bits_trama = simular_envio(
                        original, algoritmo, probabilidad)

                    if estado == "error_detectado":
                        # El receptor se dio cuenta y descarto la trama: es un fallo,
                        # pero un fallo seguro porque nadie consume datos corruptos.
                        descartados += 1
                    elif recibido == original:
                        correctos += 1
                    else:
                        # El receptor acepto la trama y el mensaje esta mal:
                        # el caso peligroso, el error pasa desapercibido.
                        fallos_silenciosos += 1

                overhead_pct = (bits_trama - bits_datos) / bits_datos * 100
                filas.append([algoritmo, longitud, probabilidad, REPETICIONES,
                              correctos / REPETICIONES,
                              fallos_silenciosos / REPETICIONES,
                              descartados / REPETICIONES,
                              bits_datos, bits_trama, round(overhead_pct, 2)])

                print(f"{algoritmo:<10} {longitud:>5} {probabilidad:>7} "
                      f"{correctos / REPETICIONES:>7.1%} "
                      f"{fallos_silenciosos / REPETICIONES:>7.1%} "
                      f"{descartados / REPETICIONES:>8.1%} "
                      f"{overhead_pct:>8.1f}%")

    with open(ARCHIVO_SALIDA, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["algoritmo", "longitud", "probabilidad", "repeticiones",
                           "tasa_exito", "tasa_fallos_silenciosos", "tasa_descartados",
                           "bits_datos", "bits_trama", "overhead_pct"])
        escritor.writerows(filas)

    print("\nResultados guardados en", ARCHIVO_SALIDA)


def main():
    correr_experimentos()


main()
