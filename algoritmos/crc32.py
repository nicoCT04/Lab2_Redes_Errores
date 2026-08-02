# CRC-32 (IEEE 802.3 / Ethernet)
# G(x) = x^32 + x^26 + x^23 + x^22 + x^16 + x^12 + x^11 + x^10
#        + x^8 + x^7 + x^5 + x^4 + x^2 + x + 1
# El bit x^32 es implicito, por eso la constante solo guarda los 32 bits bajos.
POLYNOMIAL = 0x04C11DB7
CRC_BITS = 32
MIN_DATA_BITS = 32


def _remainder(bits):
    """Residuo de dividir el polinomio formado por 'bits' entre G(x) (aritmetica modulo 2)."""
    register = 0
    for bit in bits:
        overflow = (register >> 31) & 1
        register = ((register << 1) & 0xFFFFFFFF) | bit
        if overflow:
            register ^= POLYNOMIAL
    return register


def _int_to_bits(valor, cantidad):
    return [(valor >> posicion) & 1 for posicion in range(cantidad - 1, -1, -1)]


def pad(bits):
    """El laboratorio pide n > 32; si el mensaje es menor se rellena con ceros."""
    padded = list(bits)
    while len(padded) < MIN_DATA_BITS:
        padded.append(0)
    return padded


def checksum(bits):
    """FCS de 32 bits: residuo de M(x) * x^32 entre G(x)."""
    return _remainder(pad(bits) + [0] * CRC_BITS)


def encode(bits):
    """Concatena los 32 bits de redundancia al mensaje."""
    data = pad(bits)
    return data + _int_to_bits(checksum(data), CRC_BITS)


def decode(bits):
    """El receptor divide la trama completa entre G(x). Residuo 0 significa que no
    se detectaron errores; cualquier otro residuo delata al menos un bit alterado."""
    if len(bits) <= CRC_BITS:
        raise ValueError("La trama es mas corta que los 32 bits de CRC")

    data_bits = bits[:-CRC_BITS]
    if _remainder(bits) == 0:
        return data_bits, "sin_error"
    return data_bits, "error_detectado"
