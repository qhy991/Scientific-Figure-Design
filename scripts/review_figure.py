#!/usr/bin/env python3
"""Compare exported PNGs at their placed manuscript width in offline HTML."""

import argparse
import base64
import html
import math
import struct
import zlib
from pathlib import Path
from string import Template

from export_drawio_figure import PNG_IEND, PNG_SIGNATURE

PAGE = Template("""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Figure comparison</title>
<style>
:root { --placed: ${width}mm; --accent: #5034bd; }
body { margin: 0; color: #182238; font: 14px/1.5 system-ui, sans-serif; }
main { width: max-content; margin: 1.75rem auto; padding: 0 1rem 1rem; }
h1 { font-size: 1.35rem; margin: 0 0 .8rem; letter-spacing: -.02em; }
input { accent-color: var(--accent); vertical-align: -.1rem; }
label { cursor: pointer; margin-right: 1.2rem; font-weight: 550; }
p, footer { color: #536176; font-size: .83rem; }
figure { margin: 1.15rem 0; break-inside: avoid; }
figcaption { padding: .5rem 0; border-top: 1px solid #cbd4e0;
  color: var(--accent); font-weight: 650; }
img { display: block; width: var(--placed); }
#gray:checked ~ figure img { filter: grayscale(1); }
@media screen {
  #zoom:checked ~ figure img { width: calc(3 * var(--placed)); }
}
footer { width: 50mm; border-top: 2pt solid currentColor; }
@page { margin: 12mm; }
@media print {
  input, label { display: none; }
  main { padding: 0; margin: 0 auto; }
  figure { margin: 3mm 0; }
  figcaption { padding: 1mm 0; }
}
</style>
<main>
<h1>Figure comparison · $width mm</h1>
<input type="checkbox" id="gray"><label for="gray">Grayscale</label>
<input type="checkbox" id="zoom"><label for="zoom">3× detail</label>
<p>Print at 100% scale. Check the 50 mm line with a ruler.</p>
$figures
<footer>50 mm</footer>
</main>
</html>
""")


def check_png(data: bytes) -> None:
    if not data.startswith(PNG_SIGNATURE) or not data.endswith(PNG_IEND):
        raise ValueError("expected a complete PNG")
    offset = len(PNG_SIGNATURE)
    has_pixels = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("truncated PNG chunk")
        size, tag = struct.unpack_from(">I4s", data, offset)
        end = offset + size + 8
        if end + 4 > len(data) or zlib.crc32(data[offset + 4 : end]) != (
            struct.unpack_from(">I", data, end)[0]
        ):
            raise ValueError("damaged PNG chunk")
        if offset == len(PNG_SIGNATURE):
            if tag != b"IHDR" or size != 13 or not all(
                struct.unpack_from(">II", data, offset + 8)
            ):
                raise ValueError("invalid PNG header")
        if tag == b"IDAT" and size:
            has_pixels = True
        if tag == b"IEND" and end + 4 != len(data):
            raise ValueError("unexpected data after PNG end")
        offset = end + 4
    if not has_pixels:
        raise ValueError("missing PNG image data")


def panel(path: Path, index: int) -> str:
    data = path.read_bytes()
    try:
        check_png(data)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    name = html.escape(path.name)
    encoded = base64.b64encode(data).decode("ascii")
    return (
        f"<figure><figcaption>{index}. {name}</figcaption>"
        f'<img alt="{name}" src="data:image/png;base64,{encoded}"></figure>'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path, help="PNGs in review order")
    parser.add_argument("--placed-width-mm", type=float, required=True)
    parser.add_argument("--out", type=Path, required=True, help="HTML proof")
    args = parser.parse_args()
    width = args.placed_width_mm
    if not math.isfinite(width) or width <= 0:
        parser.error("--placed-width-mm must be positive and finite")
    try:
        if args.out.exists() and any(args.out.samefile(p) for p in args.images):
            parser.error("--out would overwrite an input PNG")
        figures = "\n".join(panel(p, i) for i, p in enumerate(args.images, 1))
        args.out.write_text(PAGE.substitute(width=width, figures=figures), "utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
