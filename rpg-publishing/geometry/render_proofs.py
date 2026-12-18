"""Render canonical map SVGs as letter and A4 print-sized PDF proofs."""
import argparse
import re
from pathlib import Path

import cairosvg


PAGES = {
    'letter': (612, 792),
    'a4': (595.28, 841.89),
}


def proof(svg_text, page):
    page_w, page_h = PAGES[page]
    width = float(re.search(r'<svg[^>]* width="([0-9.]+)"', svg_text).group(1))
    height = float(re.search(r'<svg[^>]* height="([0-9.]+)"', svg_text).group(1))
    margin = 24
    scale = min((page_w - 2 * margin) / width, (page_h - 2 * margin) / height)
    draw_w, draw_h = width * scale, height * scale
    x, y = (page_w - draw_w) / 2, (page_h - draw_h) / 2
    inner = svg_text[svg_text.index('>') + 1:svg_text.rindex('</svg>')]
    wrapped = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_w}pt" height="{page_h}pt" '
               f'viewBox="0 0 {page_w} {page_h}"><rect width="100%" height="100%" fill="white"/>'
               f'<svg x="{x:g}" y="{y:g}" width="{draw_w:g}" height="{draw_h:g}" '
               f'viewBox="0 0 {width:g} {height:g}">{inner}</svg></svg>')
    return wrapped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    svg = args.source.read_text(encoding='utf-8')
    for page in PAGES:
        output = args.output_dir / f'{args.source.stem}-{page}.pdf'
        cairosvg.svg2pdf(bytestring=proof(svg, page).encode('utf-8'), write_to=str(output))


if __name__ == '__main__':
    main()
