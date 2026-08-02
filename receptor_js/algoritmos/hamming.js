'use strict';

// Hamming(7,4): 4 bits de datos y 3 de paridad por bloque.
// Traduccion del algoritmo de algoritmos/hamming.py del emisor.
const PARITY_BITS = 3;
const DATA_BITS = 4;
const BLOCK_SIZE = 7;

function encodeBlock(dataBits) {
  const [d1, d2, d3, d4] = dataBits;
  const parity1 = d1 ^ d2 ^ d4;
  const parity2 = d1 ^ d3 ^ d4;
  const parity3 = d2 ^ d3 ^ d4;
  return [parity1, parity2, d1, parity3, d2, d3, d4];
}

function decodeBlock(block) {
  const corregido = block.slice();
  const sindrome1 = corregido[0] ^ corregido[2] ^ corregido[4] ^ corregido[6];
  const sindrome2 = corregido[1] ^ corregido[2] ^ corregido[5] ^ corregido[6];
  const sindrome3 = corregido[3] ^ corregido[4] ^ corregido[5] ^ corregido[6];
  const posicionError = sindrome1 + sindrome2 * 2 + sindrome3 * 4;

  let estado = 'sin_error';
  if (posicionError !== 0) {
    corregido[posicionError - 1] ^= 1;
    estado = 'corregido';
  }

  const bitsDatos = [corregido[2], corregido[4], corregido[5], corregido[6]];
  return { bits: bitsDatos, estado: estado, posicionError: posicionError };
}

function encode(bits) {
  const rellenado = bits.slice();
  while (rellenado.length % DATA_BITS !== 0) {
    rellenado.push(0);
  }

  const codificado = [];
  for (let inicio = 0; inicio < rellenado.length; inicio += DATA_BITS) {
    codificado.push(...encodeBlock(rellenado.slice(inicio, inicio + DATA_BITS)));
  }
  return codificado;
}

// Devuelve tambien las posiciones corregidas (1-indexadas sobre la trama completa).
function decode(bits) {
  if (bits.length === 0 || bits.length % BLOCK_SIZE !== 0) {
    throw new Error('La trama no es multiplo de 7 bits');
  }

  const decodificado = [];
  const posiciones = [];
  let estadoGeneral = 'sin_error';

  for (let inicio = 0; inicio < bits.length; inicio += BLOCK_SIZE) {
    const bloque = decodeBlock(bits.slice(inicio, inicio + BLOCK_SIZE));
    if (bloque.estado === 'corregido') {
      estadoGeneral = 'corregido';
      posiciones.push(inicio + bloque.posicionError);
    }
    decodificado.push(...bloque.bits);
  }

  return { bits: decodificado, estado: estadoGeneral, posiciones: posiciones };
}

module.exports = { PARITY_BITS, DATA_BITS, BLOCK_SIZE, encodeBlock, decodeBlock, encode, decode };
