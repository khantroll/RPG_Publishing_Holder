"""Optional local PNG preview for canonical maps; geometry remains owned by cartography.py."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from cartography import THEMES, validate


def render(map_data, theme):
    validate(map_data)
    bg, floor, ink, grid, _ = THEMES[theme]
    scale, pad = 32, 22
    width = int(map_data['width'] * scale + 2 * pad)
    height = int(map_data['height'] * scale + 2 * pad)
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
    floor_layer = Image.new('RGB', image.size, floor)
    image.paste(floor_layer, mask=mask)
    draw = ImageDraw.Draw(image)
    for x in range(pad, width, scale): draw.line((x, pad, x, height-pad), fill=grid, width=1)
    for y in range(pad, height, scale): draw.line((pad, y, width-pad, y), fill=grid, width=1)
    for wall in map_data['walls']:
        a, b = (wall['from'], wall['to']) if isinstance(wall, dict) else wall
        draw.line((*xy(a), *xy(b)), fill=ink, width=4)
    for door in map_data.get('doors', []):
        x, y = xy(door['at']); draw.ellipse((x-7, y-4, x+7, y+4), fill=floor, outline=ink, width=2)
    for label in map_data['labels']:
        x, y = xy(label['at']); draw.text((x, y), label['text'], fill=ink, anchor='mm')
    return image


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: render_png.py MAP.json OUTPUT.png THEME')
    source, output, theme = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    output.parent.mkdir(parents=True, exist_ok=True)
    render(json.loads(source.read_text(encoding='utf-8')), theme).save(output)
