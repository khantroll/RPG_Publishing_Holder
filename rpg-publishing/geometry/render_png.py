"""Production PNG export: rasterize the canonical SVG, never a second geometry model."""
import json
import sys
from pathlib import Path

from cartography import render as render_svg


def svg_document(map_data, theme):
    return render_svg(map_data, theme)


def rasterize(map_data, theme, scale=1):
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError('PNG export requires CairoSVG; install requirements-rc.txt in the isolated environment') from exc
    return cairosvg.svg2png(bytestring=svg_document(map_data, theme).encode('utf-8'), scale=scale)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: render_png.py MAP.json OUTPUT.png THEME')
    source, output, theme = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(rasterize(json.loads(source.read_text(encoding='utf-8')), theme))
