from algoritmos import hamming, crc32

ALGORITMOS = ("HAMMING", "CRC32")


def verificar_y_corregir(bits, algoritmo="HAMMING"):
    """Devuelve (bits_de_datos, estado). El estado puede ser:
    sin_error, corregido (solo Hamming) o error_detectado (solo CRC-32)."""
    if algoritmo == "HAMMING":
        return hamming.decode(bits)
    if algoritmo == "CRC32":
        return crc32.decode(bits)
    raise ValueError("Algoritmo desconocido: " + str(algoritmo))


def verificar_detallado(bits, algoritmo="HAMMING"):
    """Igual que verificar_y_corregir pero agrega las posiciones corregidas."""
    if algoritmo == "HAMMING":
        return hamming.decode_detailed(bits)
    if algoritmo == "CRC32":
        bits_datos, estado = crc32.decode(bits)
        return bits_datos, estado, []
    raise ValueError("Algoritmo desconocido: " + str(algoritmo))
