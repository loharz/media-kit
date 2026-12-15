# media-kit

Utilidad de línea de comandos para preparar imágenes para web: recorre una carpeta, redimensiona lo que excede el tamaño máximo, comprime y convierte todo a WebP, conservando la estructura de subcarpetas.

Pensada para flujos de publicación de contenido: artículos, reseñas, material de prensa o fotos de producto que deben pesar poco y verse bien.

## Requisitos

- Python 3.9 o superior
- Pillow

```bash
pip install -r requirements.txt
```

## Uso

```bash
python optimize.py ENTRADA -o SALIDA [opciones]
```

Ejemplo: optimizar todas las fotos de una carpeta a un máximo de 1600 px de ancho y calidad 82.

```bash
python optimize.py fotos/ -o web/ --max-width 1600 --quality 82
```

Salida de ejemplo:

```
fotos/portada.jpg -> web/portada.webp (2480 KB -> 186 KB)
fotos/producto/frente.png -> web/producto/frente.webp (960 KB -> 74 KB)

2 imágenes optimizadas: 3440 KB -> 260 KB (92.4% menos)
```

### Opciones

| Opción | Descripción | Default |
| --- | --- | --- |
| `source` | Carpeta de entrada (obligatoria) | — |
| `-o`, `--output` | Carpeta de salida | `optimized` |
| `--max-width` | Ancho máximo en píxeles | `1600` |
| `--max-height` | Alto máximo en píxeles | `1600` |
| `--quality` | Calidad WebP, de 1 a 100 | `82` |
| `--dry-run` | Lista lo que haría sin escribir archivos | desactivado |

Formatos de entrada: JPG, PNG, WebP, TIFF y BMP.

La imagen nunca se amplía: si ya es más chica que el máximo, solo se recomprime. Una imagen ilegible se reporta en stderr y el lote continúa. Si no se encuentra ninguna imagen compatible, el comando termina con código 1, útil para scripts.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Las pruebas generan sus propias imágenes temporales y verifican la conversión, el redimensionado, los errores de entrada y el flujo completo de la CLI. También corren en GitHub Actions en cada push.

## Licencia

MIT. Ver [LICENSE](LICENSE).
