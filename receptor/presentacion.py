BITS_POR_CARACTER = 8


def decodificar(bits):
    caracteres = []
    for inicio in range(0, len(bits), BITS_POR_CARACTER):
        grupo = bits[inicio:inicio + BITS_POR_CARACTER]
        if len(grupo) < BITS_POR_CARACTER:
            break
        valor = int("".join(str(bit) for bit in grupo), 2)
        caracteres.append(chr(valor))
    # Los ceros de relleno que agregan los algoritmos aparecen como NUL al final
    return "".join(caracteres).rstrip("\x00")
