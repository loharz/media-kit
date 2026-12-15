#!/usr/bin/env python3
"""Optimiza por lotes imágenes para web: redimensiona, comprime y convierte a WebP.

Recorre una carpeta (y sus subcarpetas), redimensiona cada imagen si excede el
tamaño máximo y la guarda como WebP conservando la estructura de directorios.

Ejemplo:
    python optimize.py fotos/ -o web/ --max-width 1600 --quality 82
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def iter_images(root: Path):
    """Devuelve las imágenes compatibles dentro de root, en orden estable."""
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            yield path


def optimize_image(src: Path, dest: Path, max_width: int, max_height: int, quality: int):
    """Convierte una imagen a WebP redimensionada.

    Devuelve (salida, bytes_entrada, bytes_salida).
    """
    with Image.open(src) as im:
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        im.thumbnail((max_width, max_height), Image.LANCZOS)
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "WEBP", quality=quality, method=6)
    return dest, src.stat().st_size, dest.stat().st_size


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Optimiza imágenes para web: redimensiona, comprime y convierte a WebP."
    )
    parser.add_argument("source", help="carpeta con las imágenes de entrada")
    parser.add_argument("-o", "--output", default="optimized", help="carpeta de salida (default: optimized)")
    parser.add_argument("--max-width", type=int, default=1600, help="ancho máximo en px (default: 1600)")
    parser.add_argument("--max-height", type=int, default=1600, help="alto máximo en px (default: 1600)")
    parser.add_argument("--quality", type=int, default=82, help="calidad WebP de 1 a 100 (default: 82)")
    parser.add_argument("--dry-run", action="store_true", help="solo lista lo que haría, sin escribir archivos")
    args = parser.parse_args(argv)

    src_root = Path(args.source)
    if not src_root.is_dir():
        parser.error(f"la carpeta de entrada no existe: {src_root}")
    out_root = Path(args.output)

    total_in = total_out = count = 0
    for src in iter_images(src_root):
        rel = src.relative_to(src_root)
        dest = (out_root / rel).with_suffix(".webp")
        if args.dry_run:
            print(f"[dry-run] {src} -> {dest}")
            continue
        try:
            _, size_in, size_out = optimize_image(
                src, dest, args.max_width, args.max_height, args.quality
            )
        except Exception as exc:  # una imagen rota no debe detener el lote
            print(f"error: {src}: {exc}", file=sys.stderr)
            continue
        total_in += size_in
        total_out += size_out
        count += 1
        print(f"{src} -> {dest} ({size_in // 1024} KB -> {size_out // 1024} KB)")

    if args.dry_run:
        return 0
    if count == 0:
        print("no se encontraron imágenes compatibles", file=sys.stderr)
        return 1

    saved = 100 * (total_in - total_out) / total_in if total_in else 0.0
    print(f"\n{count} imágenes optimizadas: {total_in // 1024} KB -> {total_out // 1024} KB ({saved:.1f}% menos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
