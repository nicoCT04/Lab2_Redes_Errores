PARITY_BITS = 3
DATA_BITS = 4
BLOCK_SIZE = 7


def encode_block(data_bits):
    d1, d2, d3, d4 = data_bits
    parity1 = d1 ^ d2 ^ d4
    parity2 = d1 ^ d3 ^ d4
    parity3 = d2 ^ d3 ^ d4
    return [parity1, parity2, d1, parity3, d2, d3, d4]


def decode_block(block):
    corrected = list(block)
    syndrome_bit1 = corrected[0] ^ corrected[2] ^ corrected[4] ^ corrected[6]
    syndrome_bit2 = corrected[1] ^ corrected[2] ^ corrected[5] ^ corrected[6]
    syndrome_bit3 = corrected[3] ^ corrected[4] ^ corrected[5] ^ corrected[6]
    error_position = syndrome_bit1 + syndrome_bit2 * 2 + syndrome_bit3 * 4

    status = "sin_error"
    if error_position != 0:
        corrected[error_position - 1] ^= 1
        status = "corregido"

    data_bits = [corrected[2], corrected[4], corrected[5], corrected[6]]
    return data_bits, status, error_position


def encode(bits):
    padded = list(bits)
    while len(padded) % DATA_BITS != 0:
        padded.append(0)

    encoded = []
    for start in range(0, len(padded), DATA_BITS):
        encoded.extend(encode_block(padded[start:start + DATA_BITS]))
    return encoded


def decode_detailed(bits):
    """Igual que decode pero ademas devuelve las posiciones corregidas (1-indexadas
    sobre la trama completa), que el receptor necesita para reportarlas."""
    if len(bits) % BLOCK_SIZE != 0:
        raise ValueError("La trama no es multiplo de 7 bits")

    decoded = []
    positions = []
    overall_status = "sin_error"
    for start in range(0, len(bits), BLOCK_SIZE):
        data_bits, status, error_position = decode_block(bits[start:start + BLOCK_SIZE])
        if status == "corregido":
            overall_status = "corregido"
            positions.append(start + error_position)
        decoded.extend(data_bits)
    return decoded, overall_status, positions


def decode(bits):
    decoded, status, _ = decode_detailed(bits)
    return decoded, status