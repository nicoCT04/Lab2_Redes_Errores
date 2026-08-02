# Laboratorio 2 — Esquemas de detección y corrección de errores

CC3067 Redes · Universidad del Valle de Guatemala

Emisor y receptor implementados en **lenguajes distintos**, comunicados por sockets TCP,
sobre una arquitectura de capas (aplicación, presentación, enlace, ruido, transmisión).

| Componente | Lenguaje | Carpeta |
|---|---|---|
| Emisor | Python 3 | `emisor/` |
| Receptor | Node.js | `receptor_js/` |

Algoritmos implementados:

| Algoritmo | Tipo | Redundancia | Implementación |
|---|---|---|---|
| Hamming(7,4) | Corrección | 3 bits por cada 4 de datos (75%) | `algoritmos/hamming.py`, `receptor_js/algoritmos/hamming.js` |
| CRC-32 (IEEE 802.3) | Detección | 32 bits por trama | `algoritmos/crc32.py`, `receptor_js/algoritmos/crc32.js` |

## Requisitos

- Python 3.8 o superior (`matplotlib` solo para regenerar las gráficas)
- Node.js 12 o superior — sin dependencias externas, todo con la librería estándar

No hay nada que compilar.

## Cómo ejecutarlo

Se necesitan **dos terminales** en la raíz del repositorio.

**Terminal 1 — receptor (Node.js).** Se queda escuchando de forma permanente:

```bash
node receptor_js/app.js
```

Pide el puerto (por ejemplo `5000`) y queda a la espera.

**Terminal 2 — emisor (Python).** Una ejecución por mensaje:

```bash
python emisor/app.py
```

Pide el mensaje, el algoritmo (`1` Hamming / `2` CRC-32), la probabilidad de error por bit
(por ejemplo `0.01`) y el puerto del receptor.

### Modo manual, sin sockets

El receptor también acepta una trama pegada a mano, útil para reproducir los escenarios
de prueba del enunciado:

```bash
node receptor_js/app.js --trama "CRC32|0100100001101001000000000000000001101010110110100111000111000000"
```

## Formato de la trama

Sobre el socket viaja una cadena de texto con la forma `ALGORITMO|bits`:

```
HAMMING|0100101010101011001100100101110011010011001100110010010100011111000011
CRC32|010100100110010101100100011001010111001111011101000100110100000001000011
```

El receptor lee el prefijo para saber con qué algoritmo verificar la integridad y responde
con uno de tres estados:

- `SIN ERRORES` — la verificación no encontró alteraciones, se muestra el mensaje
- `ERROR CORREGIDO` — Hamming corrigió, se reportan las posiciones y se muestra el mensaje
- `ERROR DETECTADO` — CRC-32 detectó un error y se descarta la trama

## Pruebas

```bash
python pruebas/test_hamming.py       # Hamming en Python
python pruebas/test_crc32.py         # CRC-32 en Python (vector conocido, 1 y 2 bits, ráfagas)
python pruebas/generar_vectores.py   # genera vectores.json desde el emisor
node pruebas/test_receptor.js        # el receptor de Node debe coincidir con Python
python pruebas/escenarios.py         # los 3 escenarios del enunciado contra el receptor real
```

`generar_vectores.py` + `test_receptor.js` son la verificación cruzada entre lenguajes:
Python genera las tramas y Node debe producir exactamente los mismos bits y el mismo
diagnóstico. Hay que correr el primero antes que el segundo.

### Experimentos y gráficas

```bash
python pruebas/experimentos.py   # 500 repeticiones x 3 longitudes x 8 probabilidades x 2 algoritmos
python pruebas/graficas.py       # genera los PNG a partir de resultados.csv
```

Los experimentos usan una semilla fija (`SEMILLA = 20250802`), así que son reproducibles.

## Estructura

```
algoritmos/            Hamming y CRC-32 en Python (los usa el emisor)
emisor/                Capas del emisor: presentacion, enlace, ruido, transmision, app
receptor/              Receptor de referencia en Python; lo reutiliza el banco de pruebas
receptor_js/           Receptor oficial en Node.js, con las mismas capas
  algoritmos/          Hamming y CRC-32 portados a JavaScript
pruebas/               Tests, experimentos, gráficas y escenarios
INFORME.md / .pdf      Reporte del laboratorio
```

> El receptor **oficial** del laboratorio es el de Node.js (`receptor_js/`), que es el que
> cumple el requisito de estar en un lenguaje distinto al del emisor. La carpeta `receptor/`
> conserva el receptor equivalente en Python: sirvió como referencia para la traducción y es
> el que reutiliza `pruebas/experimentos.py` para simular miles de envíos sin abrir sockets.

## Notas de implementación

- **CRC-32**: polinomio generador estándar IEEE 802.3,
  `G(x) = x³² + x²⁶ + x²³ + x²² + x¹⁶ + x¹² + x¹¹ + x¹⁰ + x⁸ + x⁷ + x⁵ + x⁴ + x² + x + 1`
  (`0x04C11DB7` con el bit x³² implícito). Se usa división polinomial módulo 2 con registro
  inicial en cero y sin reflexión ni XOR final, que es la forma directa de `Mn(x)` que pide
  el enunciado. El emisor calcula el residuo de `M(x)·x³²`; el receptor divide la trama
  completa y comprueba que el residuo sea cero. Si el mensaje tiene menos de 32 bits se
  rellena con ceros, como indica el enunciado.
- **Hamming(7,4)**: bloques de 7 bits con 3 de paridad; el síndrome apunta directamente a la
  posición del bit alterado. El mensaje se rellena a un múltiplo de 4 bits.
- Los ceros de relleno llegan al receptor como caracteres NUL y la capa de presentación los
  recorta al final del mensaje.
- Emisor y receptor fijan la dirección `127.0.0.1` de forma explícita: `localhost` puede
  resolverse a `::1` (IPv6) en Windows mientras el socket de Python es IPv4, y entonces la
  conexión sería rechazada.
