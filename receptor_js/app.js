'use strict';

const readline = require('readline');

const transmision = require('./transmision');
const enlace = require('./enlace');
const presentacion = require('./presentacion');

function textoABits(texto) {
  return Array.from(texto, (caracter) => Number(caracter));
}

// La trama viaja como "ALGORITMO|bits", por ejemplo "CRC32|010010010...".
function procesarTrama(trama) {
  const separador = trama.indexOf('|');
  const algoritmo = separador === -1 ? '' : trama.slice(0, separador).trim().toUpperCase();
  const cadenaBits = (separador === -1 ? trama : trama.slice(separador + 1)).trim();

  console.log('-'.repeat(52));
  console.log('Algoritmo:            ', algoritmo || '(no indicado)');
  console.log('Trama recibida:       ', cadenaBits);
  console.log('Bits recibidos:       ', cadenaBits.length);

  if (!enlace.ALGORITMOS.includes(algoritmo)) {
    console.log('Estado de integridad:  ALGORITMO DESCONOCIDO');
    console.log('Resultado:             se descarta la trama');
    return;
  }

  if (!/^[01]+$/.test(cadenaBits)) {
    console.log('Estado de integridad:  TRAMA INVALIDA (se esperaban solo 0 y 1)');
    console.log('Resultado:             se descarta la trama');
    return;
  }

  let resultado;
  try {
    resultado = enlace.verificarIntegridad(textoABits(cadenaBits), algoritmo);
  } catch (error) {
    console.log('Estado de integridad:  TRAMA INVALIDA (' + error.message + ')');
    console.log('Resultado:             se descarta la trama');
    return;
  }

  if (resultado.estado === 'error_detectado') {
    console.log('Estado de integridad:  ERROR DETECTADO');
    console.log('Resultado:             se descarta la trama');
    return;
  }

  if (resultado.estado === 'corregido') {
    console.log('Estado de integridad:  ERROR CORREGIDO');
    console.log('Posiciones corregidas:', resultado.posiciones.join(', '));
  } else {
    console.log('Estado de integridad:  SIN ERRORES');
  }

  console.log('Mensaje recibido:     ', presentacion.decodificar(resultado.bits));
}

function main() {
  const argumentos = process.argv.slice(2);
  const indice = argumentos.indexOf('--trama');

  // Modo manual: procesa una trama pegada a mano, sin sockets.
  //   node receptor_js/app.js --trama "CRC32|0100100001..."
  if (indice !== -1) {
    if (!argumentos[indice + 1]) {
      console.error('Uso: node app.js --trama "ALGORITMO|bits"');
      process.exit(1);
    }
    procesarTrama(argumentos[indice + 1]);
    return;
  }

  const lector = readline.createInterface({ input: process.stdin, output: process.stdout });
  lector.question('Puerto para escuchar: ', (respuesta) => {
    lector.close();
    const puerto = Number.parseInt(respuesta, 10);
    if (!Number.isInteger(puerto) || puerto < 1 || puerto > 65535) {
      console.error('Puerto invalido');
      process.exit(1);
    }
    transmision.escuchar(puerto, procesarTrama);
  });
}

main();
