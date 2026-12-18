"""Optional local PNG preview for canonical maps; geometry remains owned by cartography.py."""
import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from cartography import THEMES, render as render_svg, validate


def svg_document(map_data, theme):
    """Return the canonical SVG document used by every raster backend."""
    return render_svg(map_data, theme)


def render(map_data, theme):
    validate(map_data)
    svg = svg_document(map_data, theme)
    try:
        import cairosvg
    except ImportError:
        cairosvg = None
    if cairosvg is not None:
        return Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode('utf-8')))).convert('RGB')
    bg, floor, ink, grid, _ = THEMES[theme]
    scale, pad = 32, 22
    width = int(map_data['width'] * scale + 2 * pad)
    map_height = int(map_data['height'] * scale + 2 * pad)
    cols = max(1, int(width // 125))
    extra = (int((len(map_data['features']) + len(map_data.get('doors', [])) + cols - 1) / cols) * 28 + 36)
    height = map_height + extra
    image = Image.new('RGB', (width, height), bg)
    draw = ImageDraw.Draw(image)

    def xy(p):
        return pad + p[0] * scale, pad + p[1] * scale

    mask = Image.new('1', image.size)
    md = ImageDraw.Draw(mask)
    for region in map_data['regions']:
        if region['kind'] == 'circle':
            x, y = xy(region['center']); r = region['radius'] * scale
            md.ellipse((x-r, y-r, x+r, y+r), fill=1)
        else:
            md.polygon([xy(p) for p in region['points']], fill=1)
        for hole in region.get('holes', []): md.polygon([xy(p) for p in hole], fill=0)
    floor_layer = Image.new('RGB', image.size, floor)
    image.paste(floor_layer, mask=mask)
    draw = ImageDraw.Draw(image)
    grid_origin = map_data.get('grid_origin', [0, 0])
    grid_layer = image.copy(); gd = ImageDraw.Draw(grid_layer)
    for x in range(pad + int(grid_origin[0]*scale), width, int(map_data['grid']*scale)): gd.line((x, pad, x, map_height-pad), fill=grid, width=1)
    for y in range(pad + int(grid_origin[1]*scale), map_height, int(map_data['grid']*scale)): gd.line((pad, y, width-pad, y), fill=grid, width=1)
    image.paste(grid_layer, mask=mask)
    draw = ImageDraw.Draw(image)
    for wall in map_data['walls']:
        a, b = (wall['from'], wall['to']) if isinstance(wall, dict) else wall
        draw.line((*xy(a), *xy(b)), fill=ink, width=4)
    for door in map_data.get('doors', []):
        x, y = xy(door['at']); draw.ellipse((x-7, y-4, x+7, y+4), fill=floor, outline=ink, width=2)
    for label in map_data['labels']:
        x, y = xy(label['at']); draw.text((x, y), label['text'], fill=ink, anchor='mm')
    draw.rectangle((0, map_height, width, height), fill='white')
    draw.text((pad, map_height + 10), f"REFEREE • {map_data['status'].upper()} • grid {map_data['grid']}", fill=ink)
    return image


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: render_png.py MAP.json OUTPUT.png THEME')
    source, output, theme = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    output.parent.mkdir(parents=True, exist_ok=True)
    render(json.loads(source.read_text(encoding='utf-8')), theme).save(output)
