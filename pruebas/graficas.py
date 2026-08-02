import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CARPETA = os.path.dirname(__file__)
ARCHIVO_ENTRADA = os.path.join(CARPETA, "resultados.csv")

ESTILO = {
    "HAMMING": {"color": "#1f77b4", "marker": "o"},
    "CRC32": {"color": "#d62728", "marker": "s"},
}


def leer_resultados():
    with open(ARCHIVO_ENTRADA, newline="", encoding="utf-8") as archivo:
        return [
            {
                "algoritmo": fila["algoritmo"],
                "longitud": int(fila["longitud"]),
                "probabilidad": float(fila["probabilidad"]),
                "tasa_exito": float(fila["tasa_exito"]),
                "tasa_fallos_silenciosos": float(fila["tasa_fallos_silenciosos"]),
                "tasa_descartados": float(fila["tasa_descartados"]),
                "overhead_pct": float(fila["overhead_pct"]),
            }
            for fila in csv.DictReader(archivo)
        ]


def serie(filas, algoritmo, longitud, columna):
    puntos = sorted(
        (fila["probabilidad"], fila[columna])
        for fila in filas
        if fila["algoritmo"] == algoritmo and fila["longitud"] == longitud
    )
    return [punto[0] for punto in puntos], [punto[1] for punto in puntos]


def grafica_por_longitud(filas, columna, titulo, etiqueta_y, archivo):
    """Un panel por cada longitud de mensaje, comparando los dos algoritmos."""
    longitudes = sorted({fila["longitud"] for fila in filas})
    figura, paneles = plt.subplots(1, len(longitudes), figsize=(14, 4.2), sharey=True)

    for panel, longitud in zip(paneles, longitudes):
        for algoritmo, estilo in ESTILO.items():
            probabilidades, valores = serie(filas, algoritmo, longitud, columna)
            panel.plot(probabilidades, valores, label=algoritmo, linewidth=1.8,
                       markersize=5, **estilo)
        panel.set_title(f"{longitud} caracteres")
        panel.set_xlabel("Probabilidad de error por bit")
        panel.grid(True, alpha=0.3)
        panel.set_ylim(-0.05, 1.05)

    paneles[0].set_ylabel(etiqueta_y)
    paneles[0].legend()
    figura.suptitle(titulo, fontsize=13)
    figura.tight_layout()

    ruta = os.path.join(CARPETA, archivo)
    figura.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(figura)
    print("Grafica guardada en", ruta)


def grafica_overhead(filas, archivo):
    longitudes = sorted({fila["longitud"] for fila in filas})
    overhead = defaultdict(dict)
    for fila in filas:
        overhead[fila["algoritmo"]][fila["longitud"]] = fila["overhead_pct"]

    posiciones = range(len(longitudes))
    ancho = 0.35
    figura, panel = plt.subplots(figsize=(7, 4.2))

    for indice, (algoritmo, estilo) in enumerate(ESTILO.items()):
        valores = [overhead[algoritmo][longitud] for longitud in longitudes]
        desplazadas = [posicion + (indice - 0.5) * ancho for posicion in posiciones]
        barras = panel.bar(desplazadas, valores, ancho, label=algoritmo, color=estilo["color"])
        panel.bar_label(barras, fmt="%.0f%%", fontsize=9)

    panel.set_xticks(list(posiciones))
    panel.set_xticklabels([f"{longitud} caracteres" for longitud in longitudes])
    panel.set_ylabel("Bits de redundancia sobre los datos (%)")
    panel.set_title("Overhead de cada algoritmo segun el tamano del mensaje")
    panel.grid(True, axis="y", alpha=0.3)
    panel.legend()
    figura.tight_layout()

    ruta = os.path.join(CARPETA, archivo)
    figura.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(figura)
    print("Grafica guardada en", ruta)


def main():
    filas = leer_resultados()

    grafica_por_longitud(
        filas, "tasa_exito",
        "Mensajes entregados correctamente al receptor",
        "Tasa de exito", "tasa_exito.png")

    grafica_por_longitud(
        filas, "tasa_fallos_silenciosos",
        "Fallos silenciosos: el receptor acepta una trama que llego corrupta",
        "Tasa de fallos silenciosos", "fallos_silenciosos.png")

    grafica_overhead(filas, "overhead.png")


main()
