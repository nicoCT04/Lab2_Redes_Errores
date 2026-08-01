import csv
import os
from collections import defaultdict

import matplotlib.pyplot as plt

ARCHIVO_ENTRADA = "pruebas/resultados.csv"
ARCHIVO_GRAFICA = "pruebas/tasa_exito.png"


def leer_resultados():
    series = defaultdict(lambda: ([], []))
    with open(ARCHIVO_ENTRADA, newline="") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            longitud = int(fila["longitud"])
            probabilidad = float(fila["probabilidad"])
            tasa_exito = float(fila["tasa_exito"])
            series[longitud][0].append(probabilidad)
            series[longitud][1].append(tasa_exito)
    return series


def generar_grafica():
    series = leer_resultados()
    for longitud, (probabilidades, tasas) in sorted(series.items()):
        plt.plot(probabilidades, tasas, marker="o", label=f"{longitud} caracteres")

    plt.title("Hamming(7,4): tasa de exito vs probabilidad de error")
    plt.xlabel("Probabilidad de error por bit")
    plt.ylabel("Tasa de mensajes correctos")
    plt.legend()
    plt.grid(True)
    plt.savefig(ARCHIVO_GRAFICA, dpi=150, bbox_inches="tight")
    print("Grafica guardada en", ARCHIVO_GRAFICA)


if __name__ == "__main__":
    generar_grafica()

def main():
    generar_grafica()

main()