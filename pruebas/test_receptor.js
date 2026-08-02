'use strict';

// Verifica que el receptor de Node.js reproduce exactamente lo que produce el
// emisor de Python. Los vectores se generan con: python pruebas/generar_vectores.py

const fs = require('fs');
const path = require('path');

const hamming = require('../receptor_js/algoritmos/hamming');
const crc32 = require('../receptor_js/algoritmos/crc32');
const enlace = require('../receptor_js/enlace');
const presentacion = require('../receptor_js/presentacion');

const ARCHIVO_VECTORES = path.join(__dirname, 'vectores.json');

let fallos = 0;

function comprobar(condicion, descripcion, esperado, obtenido) {
  if (condicion) {
    return;
  }
  fallos += 1;
  console.error('FALLO: ' + descripcion);
  console.error('   esperado: ' + esperado);
  console.error('   obtenido: ' + obtenido);
}

function textoABits(texto) {
  return Array.from(texto, (caracter) => Number(caracter));
}

function bitsATexto(bits) {
  return bits.join('');
}

function codificar(bits, algoritmo) {
  return algoritmo === 'HAMMING' ? hamming.encode(bits) : crc32.encode(bits);
}

// --- Vector de referencia del catalogo de CRC ------------------------------
function testVectorConocido() {
  const bits = [];
  for (const caracter of '123456789') {
    for (const bit of caracter.charCodeAt(0).toString(2).padStart(8, '0')) {
      bits.push(Number(bit));
    }
  }
  const valor = crc32.checksum(bits);
  comprobar(valor === 0x89a1897f, 'CRC-32 de "123456789"', '0x89a1897f', '0x' + valor.toString(16));
}

function testDivisionAMano() {
  const unoAlFinal = new Array(31).fill(0).concat([1]);
  comprobar(
    crc32.checksum(unoAlFinal) === crc32.POLYNOMIAL,
    'x^32 mod G(x) debe ser G(x) sin su termino x^32',
    '0x' + crc32.POLYNOMIAL.toString(16),
    '0x' + crc32.checksum(unoAlFinal).toString(16)
  );
}

// --- Paridad con el emisor de Python --------------------------------------
function testParidadConPython() {
  if (!fs.existsSync(ARCHIVO_VECTORES)) {
    console.error('Falta ' + ARCHIVO_VECTORES + '. Corre antes: python pruebas/generar_vectores.py');
    process.exit(1);
  }

  const vectores = JSON.parse(fs.readFileSync(ARCHIVO_VECTORES, 'utf8'));

  for (const caso of vectores.casos) {
    const etiqueta = caso.algoritmo + ' / "' + caso.mensaje + '"';
    const bitsOriginales = textoABits(caso.bits_originales);

    // 1) El emisor de Node produciria la misma trama que el de Python.
    const tramaJs = bitsATexto(codificar(bitsOriginales, caso.algoritmo));
    comprobar(tramaJs === caso.trama_esperada, etiqueta + ' - trama codificada', caso.trama_esperada, tramaJs);

    // 2) El receptor de Node decodifica igual que el de Python.
    for (const escenario of caso.escenarios) {
      const nombre = etiqueta + ' - ' + escenario.nombre;
      const resultado = enlace.verificarIntegridad(textoABits(escenario.trama_recibida), caso.algoritmo);

      comprobar(resultado.estado === escenario.estado_esperado, nombre + ' - estado',
        escenario.estado_esperado, resultado.estado);

      comprobar(bitsATexto(resultado.bits) === escenario.bits_datos_esperados, nombre + ' - bits de datos',
        escenario.bits_datos_esperados, bitsATexto(resultado.bits));

      comprobar(resultado.posiciones.join(',') === escenario.posiciones_esperadas.join(','),
        nombre + ' - posiciones corregidas',
        '[' + escenario.posiciones_esperadas.join(',') + ']', '[' + resultado.posiciones.join(',') + ']');

      const mensaje = presentacion.decodificar(resultado.bits);
      comprobar(mensaje === escenario.mensaje_esperado, nombre + ' - mensaje decodificado',
        JSON.stringify(escenario.mensaje_esperado), JSON.stringify(mensaje));
    }
  }

  console.log('Vectores comparados: ' + vectores.casos.length + ' casos, ' +
    vectores.casos.reduce((total, caso) => total + caso.escenarios.length, 0) + ' escenarios');
}

// --- Deteccion exhaustiva de errores en el receptor ------------------------
function testDeteccionExhaustiva() {
  const bits = textoABits('01010010011001010110010001100101011100110000000000000000');
  const trama = crc32.encode(bits);

  for (let posicion = 0; posicion < trama.length; posicion += 1) {
    const alterada = trama.slice();
    alterada[posicion] ^= 1;
    const resultado = crc32.decode(alterada);
    comprobar(resultado.estado === 'error_detectado',
      'CRC-32 debe detectar el bit ' + posicion, 'error_detectado', resultado.estado);
  }

  const limpia = crc32.decode(trama);
  comprobar(limpia.estado === 'sin_error', 'CRC-32 sin ruido', 'sin_error', limpia.estado);
}

function testHammingCorrigeUnBit() {
  const original = [1, 0, 1, 1];
  const trama = hamming.encode(original);

  for (let posicion = 0; posicion < trama.length; posicion += 1) {
    const alterada = trama.slice();
    alterada[posicion] ^= 1;
    const resultado = hamming.decode(alterada);
    comprobar(bitsATexto(resultado.bits) === bitsATexto(original),
      'Hamming debe corregir el bit ' + posicion, bitsATexto(original), bitsATexto(resultado.bits));
    comprobar(resultado.posiciones.join(',') === String(posicion + 1),
      'Hamming debe reportar la posicion ' + (posicion + 1),
      String(posicion + 1), resultado.posiciones.join(','));
  }
}

function testTramasInvalidas() {
  let lanzo = false;
  try {
    hamming.decode([1, 0, 1]);
  } catch (error) {
    lanzo = true;
  }
  comprobar(lanzo, 'Hamming debe rechazar tramas que no son multiplo de 7', 'error', 'sin error');

  lanzo = false;
  try {
    crc32.decode([1, 0, 1]);
  } catch (error) {
    lanzo = true;
  }
  comprobar(lanzo, 'CRC-32 debe rechazar tramas de 32 bits o menos', 'error', 'sin error');
}

function main() {
  testVectorConocido();
  testDivisionAMano();
  testParidadConPython();
  testDeteccionExhaustiva();
  testHammingCorrigeUnBit();
  testTramasInvalidas();

  if (fallos > 0) {
    console.error('\n' + fallos + ' comprobacion(es) fallaron');
    process.exit(1);
  }
  console.log('OK: el receptor de Node.js coincide con el emisor de Python');
}

main();
