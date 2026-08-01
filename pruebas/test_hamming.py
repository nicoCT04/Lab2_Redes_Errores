import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from algoritmos import hamming


def test_sin_error():
    original = [1, 0, 1, 1]
    encoded = hamming.encode(original)
    decoded, status = hamming.decode(encoded)
    assert decoded == original
    assert status == "sin_error"


def test_corrige_un_bit():
    original = [1, 0, 1, 1]
    encoded = hamming.encode(original)
    encoded[2] ^= 1
    decoded, status = hamming.decode(encoded)
    assert decoded == original
    assert status == "corregido"


def test_padding():
    original = [1, 0, 1]
    encoded = hamming.encode(original)
    assert len(encoded) == hamming.BLOCK_SIZE
    decoded, _ = hamming.decode(encoded)
    assert decoded[:3] == original


def main():
    test_sin_error()
    test_corrige_un_bit()
    test_padding()
    print("OK: todos los tests de Hamming pasaron")


main()