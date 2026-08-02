'use strict';

// CRC-32 (IEEE 802.3 / Ethernet)
// G(x) = x^32 + x^26 + x^23 + x^22 + x^16 + x^12 + x^11 + x^10
//        + x^8 + x^7 + x^5 + x^4 + x^2 + x + 1
// El bit x^32 es implicito, por eso la constante solo guarda los 32 bits bajos.
// Debe dar exactamente el mismo resultado que algoritmos/crc32.py del emisor.
const POLYNOMIAL = 0x04c11db7;
const CRC_BITS = 32;
const MIN_DATA_BITS = 32;

// En JavaScript los operadores de bits trabajan sobre enteros de 32 bits con signo,
// por eso cada paso se normaliza con >>> 0 para conservarlo sin signo.
function residuo(bits) {
  let registro = 0;
  for (const bit of bits) {
    const desborde = (registro >>> 31) & 1;
    registro = (((registro << 1) >>> 0) | bit) >>> 0;
    if (desborde) {
      registro = (registro ^ POLYNOMIAL) >>> 0;
    }
  }
  return registro >>> 0;
}

function rellenar(bits) {
  const rellenado = bits.slice();
  while (rellenado.length < MIN_DATA_BITS) {
    rellenado.push(0);
  }
  return rellenado;
}

function checksum(bits) {
  return residuo(rellenar(bits).concat(new Array(CRC_BITS).fill(0)));
}

function encode(bits) {
  const datos = rellenar(bits);
  const valor = checksum(datos);
  const redundancia = [];
  for (let posicion = CRC_BITS - 1; posicion >= 0; posicion -= 1) {
    redundancia.push((valor >>> posicion) & 1);
  }
  return datos.concat(redundancia);
}

// El receptor divide la trama completa entre G(x). Residuo 0 significa que no se
// detectaron errores; cualquier otro residuo delata al menos un bit alterado.
function decode(bits) {
  if (bits.length <= CRC_BITS) {
    throw new Error('La trama es mas corta que los 32 bits de CRC');
  }

  const bitsDatos = bits.slice(0, bits.length - CRC_BITS);
  const estado = residuo(bits) === 0 ? 'sin_error' : 'error_detectado';
  return { bits: bitsDatos, estado: estado, posiciones: [] };
}

module.exports = { POLYNOMIAL, CRC_BITS, MIN_DATA_BITS, residuo, rellenar, checksum, encode, decode };
