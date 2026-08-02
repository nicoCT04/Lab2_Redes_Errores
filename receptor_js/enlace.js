'use strict';

const hamming = require('./algoritmos/hamming');
const crc32 = require('./algoritmos/crc32');

const ALGORITMOS = ['HAMMING', 'CRC32'];

// Devuelve { bits, estado, posiciones }. El estado puede ser:
//   sin_error        - la verificacion no encontro alteraciones
//   corregido        - Hamming detecto y corrigio (posiciones trae cuales)
//   error_detectado  - CRC-32 detecto un error y la trama debe descartarse
function verificarIntegridad(bits, algoritmo) {
  if (algoritmo === 'HAMMING') {
    return hamming.decode(bits);
  }
  if (algoritmo === 'CRC32') {
    return crc32.decode(bits);
  }
  throw new Error('Algoritmo desconocido: ' + algoritmo);
}

module.exports = { ALGORITMOS, verificarIntegridad };
