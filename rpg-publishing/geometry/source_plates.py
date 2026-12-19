"""Cell-aligned architecture for the verified manuscript. Coordinates are source cells."""
import json
import re
from xml.etree import ElementTree as ET

from shapely.geometry import box, Point
from shapely.ops import unary_union

from cartography import validate, render

# Line bounds, left indent and map width. Exclude adjacent inset legends.
MAPS = {
    'floor-1': (1562, 1576, 1, 23), 'floor-2': (1581, 1597, 1, 24),
    'floor-3': (1601, 1622, 1, 32), 'floor-4': (1626, 1638, 1, 18),
    'inn-ground': (373, 380, 0, 26), 'inn-first': (393, 400, 0, 26),
    'inn-room-10': (418, 424, 0, 9), 'inn-room-3': (429, 433, 0, 6),
}
PALETTE = {'classic-blue': ('#1f6f94', '#ffffff', '#8fbdd0', '#0f3a52'),
           'monochrome': ('#303030', '#ffffff', '#bcbcbc', '#111111'),
           'parchment': ('#633923', '#fff6da', '#cfb58b', '#482317')}


def trace(lines, name, digest):
    first, last, indent, w = MAPS[name]
    original = [line[indent:indent+w].rstrip() for line in lines[first-1:last]]
    rows = [line.ljust(w) for line in original]
    h = len(rows)
    inn = name.startswith('inn')
    doors = '/\\' if inn else '\\=s'
    cells, labels, walls, openings, features = [], [], [], [], []
    for y, row in enumerate(rows):
        def origin(x, confidence='confirmed'):
            return dict(source_span=f'line {first+y}, column {x+indent+1}', confidence=confidence)
        for token in re.finditer(r'\d+', row):
            labels.append(dict(text=token.group(), at=[(token.start()+token.end())/2, y+.5],
                               provenance=origin(token.start())))
        for x, char in enumerate(row):
            if x >= len(original[y]) and not (name == 'floor-1' and y == 14):
                continue  # ragged exterior on Floor 3
            at = [x+.5, y+.5]
            if char in '-|' or char in doors:
                # Door normals inferred from the wall run, never from the type of hardware.
                vertical = char == '|' or (char == '-' and 0 < y < h-1
                    and rows[y-1][x] in '-|'+doors and rows[y+1][x] in '-|'+doors
                    and not (0 < x < w-1 and row[x-1] in '-|' and row[x+1] in '-|')) or (char in doors and not
                    (0 < x < w-1 and all(row[i] in '-|'+doors for i in (x-1, x+1))))
                dx, dy = (0, .5) if vertical else (.5, 0)
                wall = dict(id=f'w{x}-{y}', to=[at[0]+dx, at[1]+dy], provenance=origin(x, 'inferred'))
                wall['from'] = [at[0]-dx, at[1]-dy]
                walls.append(wall)
                if char in doors:
                    openings.append(dict(at=at, wall_id=wall['id'], offset=.5, width=1,
                                         orientation=0 if vertical else 90, glyph=char,
                                         type='secret' if char == 's' else 'single',
                                         provenance=origin(x)))
                continue
            cells.append((x, y))
            if char != ' ' and not char.isdigit():
                features.append(dict(at=at, kind='marker', label=char, provenance=origin(x)))
    shape = unary_union([box(x, y, x+1, y+1) for x, y in cells])
    regions = []
    for part in getattr(shape, 'geoms', [shape]):
        keys = [k['text'] for k in labels if part.contains(Point(k['at']))]
        ring = lambda r: [list(p) for p in list(r.coords)[:-1]]
        regions.append(dict(id='room-'+keys[0] if keys else f'area-{len(regions)+1}', kind='polygon',
                            points=ring(part.exterior), holes=[ring(r) for r in part.interiors],
                            keys=keys, provenance=dict(confidence='inferred', source_span=f'{first}-{last}')))
    if sorted(k for region in regions for k in region['keys']) != sorted(k['text'] for k in labels):
        raise ValueError(f'{name}: label outside floor')
    data = dict(id=name, title=name.replace('-', ' ').title(), schema_version=1, status='draft',
                source=f'Manuscript lines {first}-{last}', source_sha256=digest, grid=1, scale=None,
                width=w, height=h, regions=regions, labels=labels, features=features, walls=walls,
                doors=openings, rows=rows, notes=['Referee only. Wall axes inferred. No travel graph or measured scale.'])
    validate(data)
    return data


def plate(data, theme):
    """Use the same polygon rings and door centres as the toolkit, with book-specific marks."""
    rock, paper, grid, ink = PALETTE[theme]
    w, h, uid = data['width']*24, data['height']*24, data['id']
    paths = []
    for region in data['regions']:
        d = ''.join('M'+'L'.join(f'{24*x:g} {24*y:g}' for x,y in ring)+'Z'
                    for ring in [region['points'], *region['holes']])
        paths.append(f'<path clip-rule="evenodd" fill-rule="evenodd" d="{d}"/>')
    # The clear door cells meet the adjacent room floors without moving the wall.
    for door in data['doors']:
        x, y = door['at']
        paths.append(f'<rect x="{x*24-12}" y="{y*24-12}" width="24" height="24"/>')
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
           f'<defs><clipPath id="{uid}">{"".join(paths)}</clipPath></defs>',
           f'<rect width="{w}" height="{h}" fill="{rock}"/>']
    if theme != 'classic-blue':
        spacing = 6 if theme == 'monochrome' else 10
        marks = ''.join(f'M{i} 0l{-h} {h}' for i in range(0, w+h, spacing))
        dash = 'stroke-dasharray="1 4"' if theme == 'parchment' else ''
        out.append(f'<path d="{marks}" stroke="{paper}" opacity=".25" {dash}/>')
    lines = ''.join(f'M{x} 0V{h}' for x in range(0,w,24))+''.join(f'M0 {y}H{w}' for y in range(0,h,24))
    out.append(f'<g clip-path="url(#{uid})"><rect width="{w}" height="{h}" fill="{paper}"/>'
               f'<path d="{lines}" stroke="{grid}" stroke-width=".55"/></g>')
    for item in data['doors']+data['labels']+data['features']:
        x, y = (v*24 for v in item['at'])
        out.append(f'<g transform="translate({x} {y})" fill="{ink}">')
        if 'glyph' in item:
            out.append(f'<rect x="-8" y="-8" width="16" height="16" fill="{paper}" stroke="{rock}" stroke-width="1.7"/>')
            if item['glyph'] == '=':
                out.append('<rect x="-5" y="-1.5" width="10" height="3"/>')
            elif item['glyph'] == 's':
                out.append('<path d="M0 -6L6 0 0 6 -6 0Z"/>')
            elif uid.startswith('inn'):
                out.append(f'<path d="M-5 5L5 -5" stroke="{ink}" stroke-width="2"/>')
            else:
                out.append('<circle cx="-3.4" r="1.7"/><circle cx="3.4" r="1.7"/>')
        elif 'text' in item:
            out.append(f'<text y="7" font-family="Bookman Old Style" font-weight="700" text-anchor="middle" font-size="20">{item["text"]}</text>')
        elif item['label'] == '=':
            out.append('<rect x="-10" y="-6" width="20" height="12" rx="3"/>')
        elif item['label'] == '.':
            out.append('<circle r="3"/>')
        elif item['label'] == '"':
            out.append('<path d="M-10 0L0 -10 10 0 0 10Z" opacity=".65"/>')
        else:
            out.append(f'<circle r="9"/><text y="4.5" font-family="Bookman Old Style" font-weight="700" text-anchor="middle" font-size="14" fill="{paper}">{item["label"]}</text>')
        out.append('</g>')
    return ''.join(out)+'</svg>'


def prepare(ms, digest, folder):
    folder.mkdir(parents=True, exist_ok=False)
    for name in MAPS:
        data = trace(ms.lines, name, digest)
        (folder/f'{name}.json').write_text(json.dumps(data, indent=2), encoding='utf8')
        for theme in (*PALETTE, 'technical'):
            assets = {'canonical': render(data, theme, legend=False)}
            if theme in PALETTE:
                assets['plate'] = plate(data, theme)
            for kind, svg in assets.items():
                root = ET.fromstring(svg)
                if not root.findall('.//{*}clipPath') or root.findall('.//{*}clipPath/{*}g'):
                    raise ValueError('Missing or invalid clip geometry')
                (folder/f'{name}-{theme}-{kind}.svg').write_text(svg, encoding='utf8')
        print(name, len(data['regions']), len(data['doors']), [r['keys'] for r in data['regions'] if r['keys']])
