"""Build a private Black Pyramid map collection from the verified pilot ZIP.

The ZIP's source-grid maps are preserved verbatim. Polygonal rooms and symbols
are deliberately marked inferred because the ASCII source does not establish
all wall intervals, room extents, scale or topology.
"""
import argparse, copy, json, re, zipfile
from pathlib import Path

from cartography import render, THEMES
from render_png import rasterize
import cairosvg


FLOOR_SIZES = {1: (40, 30), 2: (45, 35), 3: (30, 25), 4: (60, 40)}
SOURCE_STYLE = {
    'classic-blue': ('#174d85', 'white'), 'monochrome': ('#222222', 'white'),
    'parchment': ('#694c2f', '#f2e2bf'), 'technical': ('#dcecf0', '#102f43')}


def _style_source_svg(source, theme):
    ink, background = SOURCE_STYLE[theme]
    result = source.replace('#174d85', ink).replace('#222222', ink).replace('fill="white"', f'fill="{background}"')
    return result


def _point(x, y, raw, width, height):
    return [round(2 + x / max(1, raw['width'] - 1) * (width - 4), 3),
            round(2 + y / max(1, raw['height'] - 1) * (height - 4), 3)]


def inferred_map(raw, floor):
    width, height = FLOOR_SIZES[floor]
    labels = raw.get('labels', [])
    regions, out_labels = [], []
    rw, rh = max(3.0, width / 10), max(2.5, height / 10)
    for label in labels:
        x, y = _point(label['x'], label['y'], raw, width, height)
        left, top = max(0.5, x-rw/2), max(0.5, y-rh/2)
        regions.append({'id': f'room-{label["id"]}', 'kind':'polygon',
                        'points': [[left,top],[min(width-.5,left+rw),top],
                                   [min(width-.5,left+rw),min(height-.5,top+rh)],
                                   [left,min(height-.5,top+rh)]],
                        'union_group':'inferred-source-room',
                        'provenance': {'confidence':'inferred', 'source_span':f'ASCII label {label["id"]}',
                                       'note':'Room polygon is a review placeholder around a source-grid label.'}})
        out_labels.append({'text':str(label['id']), 'at':[x,y], 'provenance':
                           {'confidence':'confirmed','source_span':f'ASCII label {label["id"]}'}})
    doors=[]; features=[]
    for y, row in enumerate(raw['rows']):
        for x, char in enumerate(row):
            if char in r'\\=s':
                at=_point(x,y,raw,width,height)
                doors.append({'at':at,'orientation':0 if char == '=' else 90,
                              'type':'secret' if char == 's' else ('double' if char == '=' else 'single'),
                              'state':'closed','provenance':{'confidence':'confirmed',
                              'source_span':f'Floor {floor} ASCII row {y+1}, column {x+1}',
                              'note':'Door glyph transcribed; wall attachment remains unresolved.'}})
            elif char.isalpha() and char not in ('s',):
                features.append({'kind':'marker','at':_point(x,y,raw,width,height),
                                 'label':char,'provenance':{'confidence':'confirmed',
                                 'source_span':f'Floor {floor} ASCII row {y+1}, column {x+1}'}})
    return {'schema_version':1,'id':f'black-pyramid-floor-{floor}',
            'title':f'Black Pyramid — Floor {floor} (source reconstruction)',
            'status':'draft','source':f'Verified pilot ZIP source-grid map floor-{floor}.json',
            'source_sha256':raw.get('source_sha256'),'width':width,'height':height,'grid':1,
            'scale':None,'provenance':{'confidence':'inferred','source_span':'Appendix 4 ASCII map',
            'note':'Source grid is authoritative evidence. Polygon rooms, glyph symbols and door alignment require review.'},
            'regions':regions,'walls':[],'doors':doors,'features':features,'labels':out_labels,
            'notes':['Referee-only; not player-safe or navigation-certified.',
                     'Raw source-grid JSON and SVG are preserved beside this inferred geometry.',
                     'No missing wall, room boundary or connection was silently promoted to confirmed geometry.']}


def extract(zip_path, output):
    output.mkdir(parents=True, exist_ok=True)
    maps_dir = output/'maps'; maps_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        source_text = archive.read('black_pyramid.txt')
        (output/'black_pyramid.txt').write_bytes(source_text)
        for floor in range(1,5):
            raw = json.loads(archive.read(f'maps/floor-{floor}.json'))
            (maps_dir/f'floor-{floor}-source-grid.json').write_text(json.dumps(raw,indent=2)+'\n',encoding='utf-8')
            (maps_dir/f'floor-{floor}.json').write_text(json.dumps(inferred_map(raw,floor),indent=2)+'\n',encoding='utf-8')
            for theme in ('classic-blue','monochrome','parchment','technical'):
                svg = render(inferred_map(raw,floor),theme)
                (maps_dir/f'floor-{floor}-{theme}.svg').write_text(svg,encoding='utf-8')
                (maps_dir/f'floor-{floor}-{theme}.png').write_bytes(rasterize(inferred_map(raw,floor),theme,2))
                source_name = f'maps/floor-{floor}-mono.svg' if theme == 'monochrome' else f'maps/floor-{floor}-classic.svg'
                source_svg = _style_source_svg(archive.read(source_name).decode('utf-8'), theme)
                source_path = maps_dir/f'source-grid-floor-{floor}-{theme}.svg'
                source_path.write_text(source_svg,encoding='utf-8')
                (maps_dir/f'source-grid-floor-{floor}-{theme}.png').write_bytes(cairosvg.svg2png(bytestring=source_svg.encode('utf-8'), scale=2))
            for name in ('floor-1-classic.svg','floor-1-mono.svg') if floor == 1 else ():
                (maps_dir/f'source-{name}').write_bytes(archive.read(f'maps/{name}'))
    return output


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('zip_path',type=Path); parser.add_argument('output',type=Path)
    args=parser.parse_args(); extract(args.zip_path,args.output)


if __name__ == '__main__': main()
