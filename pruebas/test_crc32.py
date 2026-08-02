import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from algoritmos import crc32

MENSAJE = "Redes"


def bits_de_texto(texto):
    bits = []
    for caracter in texto:
        bits.extend(int(bit) for bit in format(ord(caracter), "08b"))
    return bits


def test_vector_conocido():
    # Valor de referencia del catalogo de CRC para la cadena "123456789" con
    # G(x) = 0x04C11DB7, registro inicial 0, sin reflexion y sin XOR final.
    assert crc32.checksum(bits_de_texto("123456789")) == 0x89A1897F


def test_division_a_mano():
    # M(x) = 1  =>  x^32 mod G(x) = G(x) sin su termino x^32
    assert crc32.checksum([0] * 31 + [1]) == crc32.POLYNOMIAL
    assert crc32.checksum([0] * 32) == 0


def test_sin_error():
    original = bits_de_texto(MENSAJE)
    trama = crc32.encode(original)
    assert len(trama) == len(original) + crc32.CRC_BITS

    datos, estado = crc32.decode(trama)
    assert datos == original
    assert estado == "sin_error"


def test_residuo_de_la_trama_es_cero():
    # Propiedad clave: la trama completa es un multiplo exacto de G(x)
    trama = crc32.encode(bits_de_texto(MENSAJE))
    assert crc32._remainder(trama) == 0


def test_padding_mensaje_corto():
    original = bits_de_texto("Hi")  # 16 bits, menos de los 32 que pide el enunciado
    trama = crc32.encode(original)
    assert len(trama) == crc32.MIN_DATA_BITS + crc32.CRC_BITS

    datos, estado = crc32.decode(trama)
    assert estado == "sin_error"
    assert datos[:len(original)] == original
    assert datos[len(original):] == [0] * (crc32.MIN_DATA_BITS - len(original))


def test_detecta_todos_los_errores_de_un_bit():
    trama = crc32.encode(bits_de_texto(MENSAJE))
    for posicion in range(len(trama)):
        alterada = list(trama)
        alterada[posicion] ^= 1
        _, estado = crc32.decode(alterada)
        assert estado == "error_detectado", "no detecto el bit " + str(posicion)


def test_detecta_todos_los_errores_de_dos_bits():
    trama = crc32.encode(bits_de_texto(MENSAJE))
    for primera in range(len(trama)):
        for segunda in range(primera + 1, len(trama)):
            alterada = list(trama)
            alterada[primera] ^= 1
            alterada[segunda] ^= 1
            _, estado = crc32.decode(alterada)
            assert estado == "error_detectado"


def test_detecta_rafagas_de_hasta_32_bits():
    trama = crc32.encode(bits_de_texto(MENSAJE))
    for longitud in range(1, crc32.CRC_BITS + 1):
        for inicio in range(len(trama) - longitud + 1):
            alterada = list(trama)
            # Una rafaga altera el primer y el ultimo bit del tramo, y el resto al azar;
            # aqui se usa el peor caso deterministico: invertir todo el tramo.
            for posicion in range(inicio, inicio + longitud):
                alterada[posicion] ^= 1
            _, estado = crc32.decode(alterada)
            assert estado == "error_detectado"


def test_error_indetectable_multiplo_del_polinomio():
    # Debilidad estructural: si el patron de error es un multiplo de G(x), el residuo
    # sigue siendo 0 y el CRC no lo ve. El multiplo mas corto es el propio G(x),
    # que corresponde a invertir 15 bits en las posiciones marcadas por el polinomio.
    trama = crc32.encode(bits_de_texto(MENSAJE))
    patron = [1] + [(crc32.POLYNOMIAL >> posicion) & 1 for posicion in range(31, -1, -1)]

    alterada = list(trama)
    for desplazamiento, bit in enumerate(patron):
        alterada[desplazamiento] ^= bit

    assert alterada != trama
    assert sum(patron) == 15
    _, estado = crc32.decode(alterada)
    assert estado == "sin_error", "este patron deberia pasar desapercibido"


def main():
    test_vector_conocido()
    test_division_a_mano()
    test_sin_error()
    test_residuo_de_la_trama_es_cero()
    test_padding_mensaje_corto()
    test_detecta_todos_los_errores_de_un_bit()
    test_detecta_todos_los_errores_de_dos_bits()
    test_detecta_rafagas_de_hasta_32_bits()
    test_error_indetectable_multiplo_del_polinomio()
    print("OK: todos los tests de CRC-32 pasaron")


main()
