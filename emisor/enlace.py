from algoritmos import hamming, crc32

ALGORITMOS = ("HAMMING", "CRC32")


def calcular_integridad(bits, algoritmo="HAMMING"):
    if algoritmo == "HAMMING":
        return hamming.encode(bits)
    if algoritmo == "CRC32":
        return crc32.encode(bits)
    raise ValueError("Algoritmo desconocido: " + str(algoritmo))
