"""Genera pruebas/vectores.json a partir del emisor en Python.

El receptor de Node.js consume ese archivo en pruebas/test_receptor.js y debe
reproducir exactamente la misma salida. Es la prueba de que los dos lenguajes
implementan el mismo algoritmo bit por bit.
"""
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from emisor import presentacion as presentacion_emisor
from emisor import enlace as enlace_emisor
from receptor import enlace as enlace_receptor
from receptor import presentacion as presentacion_receptor

ARCHIVO_SALIDA = os.path.join(os.path.dirname(__file__), "vectores.json")

# Tres mensajes de distinta longitud, como pide la guia del laboratorio.
MENSAJES = ["Hi", "Redes", "Laboratorio 2 de Redes"]
ALGORITMOS = ["HAMMING", "CRC32"]


def bits_a_texto(bits):
    return "".join(str(bit) for bit in bits)


def voltear(bits, posiciones):
    alterada = list(bits)
    for posicion in posiciones:
        alterada[posicion] ^= 1
    return alterada


def construir_escenarios(trama):
    """Los tres escenarios de prueba del enunciado: 0, 1 y 2 errores.
    Los dos errores se colocan dentro del mismo bloque de Hamming a proposito,
    porque es ahi donde el algoritmo de correccion falla."""
    return [
        ("cero errores", []),
        ("un error", [5]),
        ("dos errores", [0, 1]),
    ]


def main():
    casos = []

    for mensaje in MENSAJES:
        bits_originales = presentacion_emisor.codificar(mensaje)

        for algoritmo in ALGORITMOS:
            trama = enlace_emisor.calcular_integridad(bits_originales, algoritmo)
            escenarios = []

            for nombre, posiciones in construir_escenarios(trama):
                recibida = voltear(trama, posiciones)
                bits_datos, estado, corregidas = enlace_receptor.verificar_detallado(recibida, algoritmo)
                escenarios.append({
                    "nombre": nombre,
                    "bits_volteados": posiciones,
                    "trama_recibida": bits_a_texto(recibida),
                    "estado_esperado": estado,
                    "posiciones_esperadas": corregidas,
                    "bits_datos_esperados": bits_a_texto(bits_datos),
                    "mensaje_esperado": presentacion_receptor.decodificar(bits_datos),
                })

            casos.append({
                "mensaje": mensaje,
                "algoritmo": algoritmo,
                "bits_originales": bits_a_texto(bits_originales),
                "trama_esperada": bits_a_texto(trama),
                "overhead_bits": len(trama) - len(bits_originales),
                "escenarios": escenarios,
            })

    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as archivo:
        json.dump({"casos": casos}, archivo, indent=2, ensure_ascii=False)

    print("Vectores generados en", ARCHIVO_SALIDA)
    print("Casos:", len(casos), "| escenarios:", sum(len(c["escenarios"]) for c in casos))


main()
