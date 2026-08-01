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

LONGITUDES = [4, 20, 100]
PROBABILIDADES = [0.0, 0.01, 0.02, 0.05, 0.1, 0.2]
REPETICIONES = 300
ARCHIVO_SALIDA = "pruebas/resultados.csv"


def mensaje_aleatorio(longitud):
    return "".join(random.choice(string.ascii_letters) for _ in range(longitud))


def simular_envio(mensaje, probabilidad_error):
    bits = presentacion_emisor.codificar(mensaje)
    trama_codificada = enlace_emisor.calcular_integridad(bits)
    trama_con_ruido = ruido.aplicar_ruido(trama_codificada, probabilidad_error)
    bits_datos, estado = enlace_receptor.verificar_y_corregir(trama_con_ruido)
    mensaje_recibido = presentacion_receptor.decodificar(bits_datos)
    return mensaje_recibido, estado


def correr_experimentos():
    filas = []
    for longitud in LONGITUDES:
        for probabilidad in PROBABILIDADES:
            correctos = 0
            fallos_silenciosos = 0
            for _ in range(REPETICIONES):
                original = mensaje_aleatorio(longitud)
                recibido, estado = simular_envio(original, probabilidad)
                if recibido == original:
                    correctos += 1
                elif estado != "sin_error":
                    fallos_silenciosos += 1
            tasa_exito = correctos / REPETICIONES
            filas.append([longitud, probabilidad, tasa_exito, fallos_silenciosos])
            print(f"longitud={longitud:4}  prob={probabilidad:<5}  "
                  f"exito={tasa_exito:.2%}")

    with open(ARCHIVO_SALIDA, "w", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["longitud", "probabilidad", "tasa_exito", "fallos_silenciosos"])
        escritor.writerows(filas)
    print("Resultados guardados en", ARCHIVO_SALIDA)


def main():
    correr_experimentos()

main()