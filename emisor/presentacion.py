BITS_POR_CARACTER = 8


def codificar(texto):
    bits = []
    for caracter in texto:
        binario = format(ord(caracter), "08b")
        bits.extend(int(bit) for bit in binario)
    return bits