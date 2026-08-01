import random


def aplicar_ruido(bits, probabilidad_error):
    con_ruido = []
    for bit in bits:
        if random.random() < probabilidad_error:
            con_ruido.append(bit ^ 1)
        else:
            con_ruido.append(bit)
    return con_ruido