'use strict';

const BITS_POR_CARACTER = 8;
// Caracter NUL: los ceros de relleno que agregan los algoritmos llegan asi.
const RELLENO = String.fromCharCode(0);

function decodificar(bits) {
  const caracteres = [];
  for (let inicio = 0; inicio + BITS_POR_CARACTER <= bits.length; inicio += BITS_POR_CARACTER) {
    const grupo = bits.slice(inicio, inicio + BITS_POR_CARACTER);
    caracteres.push(String.fromCharCode(parseInt(grupo.join(''), 2)));
  }

  let texto = caracteres.join('');
  while (texto.endsWith(RELLENO)) {
    texto = texto.slice(0, -1);
  }
  return texto;
}

module.exports = { BITS_POR_CARACTER, decodificar };
