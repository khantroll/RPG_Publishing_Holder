"""Build a private Black Pyramid map collection from the verified pilot ZIP.

The ZIP's source-grid maps are preserved verbatim. Polygonal rooms and symbols
are deliberately marked inferred because the ASCII source does not establish
all wall intervals, room extents, scale or topology.
"""
import argparse, copy, hashlib, json, re, zipfile
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union

from cartography import render, THEMES
from source_plates import trace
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


def traced_map(raw, source_svg, floor):
    """Polygonize the recovered wall trace and attach source door glyphs."""
    view = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', source_svg)
    sx = float(view.group(1)) / 24 if view else raw['width']
    sy = float(view.group(2)) / 24 if view else raw['height']
    line_re = re.compile(r'<path d="M\s*([0-9.\-]+)\s+([0-9.\-]+)\s+L\s*([0-9.\-]+)\s+([0-9.\-]+)"[^>]*stroke-width="3\.2"')
    segments=[]
    for match in line_re.finditer(source_svg):
        a=[float(match.group(1))/24,float(match.group(2))/24]
        b=[float(match.group(3))/24,float(match.group(4))/24]
        segments.append((a,b))
    merged=unary_union([LineString([a,b]) for a,b in segments])
    regions=[]
    for index, poly in enumerate(polygonize(merged),1):
        if poly.area < .01: continue
        coords=[[round(x,4),round(y,4)] for x,y in poly.exterior.coords[:-1]]
        holes=[[[round(x,4),round(y,4)] for x,y in ring.coords[:-1]] for ring in poly.interiors]
        region={'id':f'traced-region-{index}','kind':'polygon','points':coords,
                'provenance':{'confidence':'inferred','source_span':f'Floor {floor} recovered SVG wall trace',
                'note':'Polygon is produced by polygonizing the recovered wall network; room semantics remain source-keyed.'}}
        if holes: region['holes']=holes
        regions.append(region)
    walls=[]
    for index,(a,b) in enumerate(segments,1):
        walls.append({'id':f'wall-{index}','from':a,'to':b,
                      'provenance':{'confidence':'inferred','source_span':f'Floor {floor} recovered SVG wall trace'}})
    labels=[]; doors=[]; features=[]
    for y,row in enumerate(raw['rows']):
        for x,char in enumerate(row):
            at=[round(x+2,3),round(y+1.5,3)]
            if char in r'\\=s':
                nearest=None
                for wall in walls:
                    a,b=wall['from'],wall['to']; line=LineString([a,b]); distance=line.distance(Point(at)); projected=line.project(Point(at)); length=line.length
                    if projected >= .25 and projected <= length-.25 and (nearest is None or distance<nearest[0]): nearest=(distance,wall,projected,length)
                door={'at':at,'orientation':90 if char!='=' else 0,'type':'secret' if char=='s' else ('double' if char=='=' else 'single'),'state':'closed',
                      'provenance':{'confidence':'confirmed','source_span':f'Floor {floor} ASCII row {y+1}, column {x+1}'}}
                if nearest and nearest[0] < .75:
                    wall=nearest[1]; a,b=wall['from'],wall['to']; length=nearest[3]; projected=nearest[2]
                    door.update({'wall_id':wall['id'],'offset':round(projected,4),'width':.5})
                    tangent=__import__('math').degrees(__import__('math').atan2(b[1]-a[1],b[0]-a[0])) % 180; door['orientation']=round((tangent+90)%180,4)
                doors.append(door)
            elif char.isalpha() and char != 's':
                features.append({'kind':'marker','at':at,'label':char,'provenance':{'confidence':'confirmed','source_span':f'Floor {floor} ASCII row {y+1}, column {x+1}'}})
    for label in raw.get('labels',[]): labels.append({'text':str(label['id']),'at':[label['x']+2,label['y']+1.5], 'provenance':{'confidence':'confirmed','source_span':f'ASCII label {label["id"]}'}})
    return {'schema_version':1,'id':f'black-pyramid-floor-{floor}','title':f'Black Pyramid — Floor {floor} (traced reconstruction)','status':'draft',
            'source':f'Verified recovered SVG/ASCII source for floor-{floor}','source_sha256':raw.get('source_sha256'),'width':sx,'height':sy,'grid':1,'scale':None,
            'provenance':{'confidence':'inferred','source_span':'Appendix 4 ASCII map and recovered pilot SVG','note':'Wall network is traced from recovered vector evidence; room semantics and unresolved source details remain separately marked.'},
            'regions':regions,'walls':walls,'doors':doors,'features':features,'labels':labels,
            'notes':['Referee-only; source-grid appendix retained.','Polygonized floor regions are not player-safe or navigation-certified.']}


def extract(zip_path, output):
    output.mkdir(parents=True, exist_ok=True)
    maps_dir = output/'maps'; maps_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        source_text = archive.read('black_pyramid.txt')
        (output/'black_pyramid.txt').write_bytes(source_text)
        for floor in range(1,5):
            raw = json.loads(archive.read(f'maps/floor-{floor}.json'))
            (maps_dir/f'floor-{floor}-source-grid.json').write_text(json.dumps(raw,indent=2)+'\n',encoding='utf-8')
            source_svg_text = archive.read(f'maps/floor-{floor}-classic.svg').decode('utf-8')
            digest = hashlib.sha256(source_text).hexdigest()
            if digest == 'a1c422ab23af901f69ff6e60b87fa13299f8c568c85b3042b13130ba02f26fd9':
                traced = trace(source_text.decode('utf8').splitlines(), f'floor-{floor}', digest)
            else:
                traced = traced_map(raw, source_svg_text, floor)
            (maps_dir/f'floor-{floor}.json').write_text(json.dumps(traced,indent=2)+'\n',encoding='utf-8')
            for theme in ('classic-blue','monochrome','parchment','technical'):
                svg = render(traced,theme)
                (maps_dir/f'floor-{floor}-{theme}.svg').write_text(svg,encoding='utf-8')
                (maps_dir/f'floor-{floor}-{theme}.png').write_bytes(rasterize(traced,theme,2))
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
