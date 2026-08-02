'use strict';

const net = require('net');

// Se fija la direccion IPv4 explicita: "localhost" puede resolverse a ::1 (IPv6)
// y el emisor de Python abre el socket como AF_INET (IPv4), asi no coincidirian.
const HOST = '127.0.0.1';

// El receptor se queda escuchando de forma permanente; cada conexion entrante
// entrega una trama completa cuando el emisor cierra el socket.
function escuchar(puerto, alRecibir) {
  const servidor = net.createServer((conexion) => {
    conexion.setEncoding('utf8');
    let datos = '';

    conexion.on('data', (parte) => {
      datos += parte;
    });
    conexion.on('end', () => {
      alRecibir(datos);
    });
    conexion.on('error', (error) => {
      console.error('Error en la conexion:', error.message);
    });
  });

  servidor.on('error', (error) => {
    console.error('No se pudo escuchar en el puerto ' + puerto + ':', error.message);
    process.exit(1);
  });

  servidor.listen(puerto, HOST, () => {
    console.log('Receptor escuchando en el puerto', puerto);
  });

  return servidor;
}

module.exports = { HOST, escuchar };
