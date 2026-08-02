"""Ejecuta los tres escenarios de prueba del enunciado contra el receptor real de Node.js.

Prueba 1: cero errores
Prueba 2: un bit alterado
Prueba 3: dos bits alterados (dentro del mismo bloque de Hamming)

Requiere haber corrido antes: python pruebas/generar_vectores.py
"""
import sys
import os
import json
import subprocess

# Los mensajes corruptos traen caracteres acentuados; sin esto, al redirigir la salida
# a un archivo Windows usa la codificacion local y se pierden.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CARPETA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(CARPETA)
ARCHIVO_VECTORES = os.path.join(CARPETA, "vectores.json")
APP_RECEPTOR = os.path.join(RAIZ, "receptor_js", "app.js")


def main():
    if not os.path.exists(ARCHIVO_VECTORES):
        print("Falta vectores.json. Corre antes: python pruebas/generar_vectores.py")
        sys.exit(1)

    with open(ARCHIVO_VECTORES, encoding="utf-8") as archivo:
        datos = json.load(archivo)

    for caso in datos["casos"]:
        print("=" * 70)
        print('MENSAJE "{}"  |  ALGORITMO {}'.format(caso["mensaje"], caso["algoritmo"]))
        print("  bits de datos: {}   trama: {}   redundancia: {} bits".format(
            len(caso["bits_originales"]), len(caso["trama_esperada"]), caso["overhead_bits"]))

        for escenario in caso["escenarios"]:
            volteados = escenario["bits_volteados"]
            print()
            print(">> Prueba '{}'  (bits alterados: {})".format(
                escenario["nombre"], volteados if volteados else "ninguno"))

            trama = caso["algoritmo"] + "|" + escenario["trama_recibida"]
            # Node escribe en UTF-8; sin indicarlo, Python lo decodifica con la
            # codificacion local de Windows y los acentos salen como simbolos raros.
            resultado = subprocess.run(
                ["node", APP_RECEPTOR, "--trama", trama],
                capture_output=True, text=True, encoding="utf-8")

            print(resultado.stdout.rstrip())
            if resultado.stderr.strip():
                print(resultado.stderr.rstrip())

        print()


main()
