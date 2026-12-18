"""Deterministic geometric referee maps; no external assets or network."""
import argparse, hashlib, html, json, math
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
THEMES = json.loads((ASSETS / 'themes.json').read_text(encoding='utf-8'))
SYMBOLS = json.loads((ASSETS / 'symbols.json').read_text(encoding='utf-8'))

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def number(x):
    return type(x) in (int,float) and math.isfinite(x)

def _provenance(value, field):
    if value is None:
        return
    if not isinstance(value, dict):
        raise ValueError(f'{field} provenance must be an object')
    if 'confidence' in value and value['confidence'] not in ('confirmed', 'inferred', 'unresolved'):
        raise ValueError(f'{field} has invalid confidence')
    if 'source_span' in value and not isinstance(value['source_span'], str):
        raise ValueError(f'{field} source_span must be text')


def _segment(item, name='wall'):
    if isinstance(item, dict):
        points = item.get('from'), item.get('to')
    else:
        points = item if len(item) == 2 else (None, None)
    if points[0] is None or points[1] is None:
        raise ValueError(f'Invalid {name} segment')
    return points


def _orientation(value):
    if value is not None and (not number(value) or not 0 <= value < 360):
        raise ValueError('Invalid orientation')


def _cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def _ring_area(points):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points, points[1:]+points[:1])) / 2


def _point_in_ring(point, ring):
    inside = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if ((a[1] > point[1]) != (b[1] > point[1])) and point[0] < (b[0]-a[0])*(point[1]-a[1])/(b[1]-a[1])+a[0]:
            inside = not inside
    return inside


def _segments_cross(a, b, c, d):
    return (_cross(a,b,c)*_cross(a,b,d) < 0 and _cross(c,d,a)*_cross(c,d,b) < 0)


def _on_segment(a, b, p):
    return abs(_cross(a, b, p)) < 1e-9 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def _wall_data(wall):
    if isinstance(wall, dict):
        return wall.get('from'), wall.get('to'), wall.get('id')
    return (wall[0], wall[1], None) if isinstance(wall, list) and len(wall) == 2 else (None, None, None)


def _region_ids(m):
    return [r.get('id', f'region-{i+1}') for i, r in enumerate(m['regions'])]


def _door_position(wall, offset):
    a, b, _ = _wall_data(wall)
    length = math.dist(a, b)
    return [a[0] + (b[0]-a[0])*offset/length, a[1] + (b[1]-a[1])*offset/length]


def validate(m, check_label_collisions=True):
    if not isinstance(m, dict): raise ValueError('Map must be an object')
    if m.get('schema_version')!=1 or m.get('status') not in ('draft','reviewed') or not m.get('source'):
        raise ValueError('Version, status and source required')
    if not isinstance(m.get('id'), str) or not m['id'].strip() or not isinstance(m.get('title'), str) or not m['title'].strip():
        raise ValueError('Map id and title required')
    for key in ('width', 'height', 'grid', 'regions', 'walls', 'features', 'labels'):
        if key not in m: raise ValueError(f'Missing map field: {key}')
    w,h,g=m['width'],m['height'],m['grid']
    if not all(number(v) and v>0 for v in (w,h,g)) or max(w,h)>1000 or g<.25: raise ValueError('Invalid map dimensions/grid')
    def point(p):
        if len(p)!=2 or not all(number(v) for v in p) or not(0<=p[0]<=w and 0<=p[1]<=h): raise ValueError('Point outside map')
    def polygon(p):
        if not isinstance(p, list): raise ValueError('Invalid polygon')
        if len(p)<3 or len({tuple(v) for v in p})!=len(p): raise ValueError('Invalid polygon')
        for v in p: point(v)
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))
        if abs(area)<1e-8: raise ValueError('Zero-area polygon')
        def cross(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        def intersects(a,b,c,d):
            def on(a,b,c): return abs(cross(a,b,c))<1e-9 and all(min(a[i],b[i])-1e-9<=c[i]<=max(a[i],b[i])+1e-9 for i in (0,1))
            return (cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0) or any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)))
        edges=list(zip(p,p[1:]+p[:1]))
        for i,(a,b) in enumerate(edges):
            for j,(c,d) in enumerate(edges):
                if j>i+1 and not(i==0 and j==len(edges)-1) and intersects(a,b,c,d): raise ValueError('Self-intersecting polygon')
    if not m['regions']: raise ValueError('No floor regions')
    region_ids = _region_ids(m)
    if len(set(region_ids)) != len(region_ids): raise ValueError('Duplicate region id')
    for r in m['regions']:
        if not isinstance(r, dict) or 'kind' not in r: raise ValueError('Invalid region')
        _provenance(r.get('provenance'), 'Region')
        if r['kind']=='polygon':
            polygon(r['points'])
            outer = r['points']
            holes = r.get('holes', [])
            for hole in holes:
                polygon(hole)
                if not _point_in_ring(hole[0], outer): raise ValueError('Hole outside region')
                if any(_on_segment(a, b, p) for p in hole for a, b in zip(outer, outer[1:]+outer[:1])): raise ValueError('Hole touches region boundary')
                if any(_segments_cross(a,b,c,d) for a,b in zip(hole,hole[1:]+hole[:1]) for c,d in zip(outer,outer[1:]+outer[:1])):
                    raise ValueError('Hole crosses region boundary')
            for i, hole in enumerate(holes):
                if any(_point_in_ring(other[0], hole) or _point_in_ring(hole[0], other) for other in holes[i+1:]):
                    raise ValueError('Overlapping holes')
        elif r['kind']=='circle':
            point(r['center']); x,y=r['center']; rad=r['radius']
            if not number(rad) or not 0<rad<=min(x,y,w-x,h-y): raise ValueError('Invalid circle')
        else: raise ValueError('Unknown region')
    wall_ids = []
    for i, wall in enumerate(m['walls']):
        a,b,wid = _wall_data(wall)
        if a is None or b is None: raise ValueError('Invalid wall segment')
        point(a);point(b)
        if a==b: raise ValueError('Zero-length wall')
        wid = wid or f'wall-{i+1}'
        if wid in wall_ids: raise ValueError('Duplicate wall id')
        wall_ids.append(wid)
        if isinstance(wall, dict):
            if wall.get('regions') is not None and (not isinstance(wall['regions'], list) or any(x not in region_ids for x in wall['regions'])):
                raise ValueError('Wall references unknown region')
            for opening in wall.get('openings', []):
                if not isinstance(opening, dict) or not number(opening.get('start')) or not number(opening.get('end')) or not 0 <= opening['start'] < opening['end'] <= math.dist(a,b):
                    raise ValueError('Invalid wall opening')
        _provenance(wall.get('provenance') if isinstance(wall, dict) else None, 'Wall')
    for door in m.get('doors', []):
        if not isinstance(door, dict) or 'at' not in door: raise ValueError('Invalid door')
        point(door['at']); _orientation(door.get('orientation'))
        if 'opening' in door and door['opening'] not in ('single', 'double', 'locked', 'secret'):
            raise ValueError('Invalid door opening')
        _provenance(door.get('provenance'), 'Door')
        if 'wall_id' in door:
            if door['wall_id'] not in wall_ids: raise ValueError('Door references unknown wall')
            if not number(door.get('offset')) or not number(door.get('width')) or door['offset'] < 0 or door['width'] <= 0: raise ValueError('Invalid door interval')
            wall = m['walls'][wall_ids.index(door['wall_id'])]; a,b,_ = _wall_data(wall); length = math.dist(a,b)
            if door['offset'] + door['width']/2 > length: raise ValueError('Door opening outside wall')
            expected = _door_position(wall, door['offset'])
            if math.dist(expected, door['at']) > 1e-6: raise ValueError('Door position does not match wall offset')
            if door.get('orientation') is not None:
                tangent = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
                normal = (tangent + 90) % 180
                if min(abs(door['orientation'] % 180-normal), 180-abs(door['orientation'] % 180-normal)) > 1e-6:
                    raise ValueError('Door orientation is not normal to wall')
        elif m.get('status') == 'reviewed':
            raise ValueError('Reviewed doors require wall_id, offset and width')
    intervals = {}
    for door in m.get('doors', []):
        if 'wall_id' in door:
            interval = (door['offset'] - door['width']/2, door['offset'] + door['width']/2)
            intervals.setdefault(door['wall_id'], []).append(interval)
    for wall_id, values in intervals.items():
        values.sort()
        if any(a[1] > b[0] for a, b in zip(values, values[1:])):
            raise ValueError(f'Overlapping door openings on {wall_id}')
    for f in m['features']:
        if not isinstance(f, dict) or 'kind' not in f or 'at' not in f: raise ValueError('Invalid feature')
        point(f['at'])
        if f['kind'] not in SYMBOLS or not number(f.get('angle',0)): raise ValueError('Invalid feature')
        _provenance(f.get('provenance'), 'Feature')
    ids=[]
    for label in m['labels']:
        if not isinstance(label, dict) or 'at' not in label or 'text' not in label: raise ValueError('Invalid label')
        point(label['at']); ids.append(label['text'])
        if not isinstance(label['text'],str) or not label['text'].strip(): raise ValueError('Empty label')
        _provenance(label.get('provenance'), 'Label')
        if 'collision_radius' in label and (not number(label['collision_radius']) or label['collision_radius'] <= 0):
            raise ValueError('Invalid label collision radius')
    if len(set(ids))!=len(ids): raise ValueError('Duplicate label')
    if check_label_collisions:
        labels = [(l['at'], l.get('collision_radius', .45), l['text']) for l in m['labels']]
        for i, (a, ar, _) in enumerate(labels):
            for b, br, _ in labels[i + 1:]:
                if math.dist(a, b) < ar + br:
                    raise ValueError('Colliding labels')
    scale = m.get('scale')
    if scale is not None:
        if not isinstance(scale, dict) or not number(scale.get('units_per_grid')) or scale['units_per_grid'] <= 0:
            raise ValueError('Invalid physical scale')
        if not isinstance(scale.get('unit'), str) or not scale['unit'].strip():
            raise ValueError('Scale unit required')
    if m.get('provenance') is not None: _provenance(m['provenance'], 'Map')
    for link in m.get('connections', []):
        if not isinstance(link, dict) or link.get('from') not in region_ids or link.get('to') not in region_ids:
            raise ValueError('Connection references unknown region')
        if link.get('kind', 'traversable') not in ('traversable', 'clue'):
            raise ValueError('Invalid connection kind')
    origin = m.get('grid_origin', [0, 0])
    if not isinstance(origin, list) or len(origin) != 2 or not all(number(v) for v in origin): raise ValueError('Invalid grid origin')
    return True


def adjacency(m, traversable_only=True):
    """Return explicit room adjacency; clue edges are excluded by default."""
    validate(m)
    ids = _region_ids(m)
    result = {region_id: set() for region_id in ids}
    for link in m.get('connections', []):
        if not traversable_only or link.get('kind', 'traversable') == 'traversable':
            result[link['from']].add(link['to']); result[link['to']].add(link['from'])
    walls = {(_wall_data(w)[2] or f'wall-{i+1}'): w for i, w in enumerate(m['walls'])}
    for door in m.get('doors', []):
        wall = walls.get(door.get('wall_id'))
        regions = wall.get('regions', []) if isinstance(wall, dict) else []
        if door.get('opening') != 'secret' and len(regions) == 2:
            result[regions[0]].add(regions[1]); result[regions[1]].add(regions[0])
    return {key: sorted(value) for key, value in result.items()}

def render(m,theme='classic-blue',legend=True):
    validate(m)
    bg,floor,ink,grid,texture=THEMES[theme]; w,h,g=m['width'],m['height'],m['grid']; s=32; pad=22
    esc=html.escape; title=esc(m['title']); kinds=sorted({f['kind'] for f in m['features']}); W=w*s+2*pad; H=h*s+2*pad; cols=max(1,int(W//125)); extra=(math.ceil((len(kinds)+len(m.get('doors', [])))/cols)*28+36) if legend else 0
    def xy(p): return (pad+p[0]*s,pad+p[1]*s)
    def shape(r):
        if r['kind']=='circle':
            x,y=xy(r['center']);return f'<circle cx="{x}" cy="{y}" r="{r["radius"]*s}"/>'
        return '<polygon points="'+' '.join(f'{x},{y}' for x,y in map(xy,r['points']))+'"/>'
    shapes=''.join(map(shape,m['regions'])); holes=''.join('<polygon points="'+' '.join(f'{x},{y}' for x,y in map(xy,h))+'"/>' for r in m['regions'] for h in r.get('holes', [])); step=g*s; ox,oy=m.get('grid_origin',[0,0]);
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+extra}" viewBox="0 0 {W} {H+extra}">',f'<title>{title} — referee {m["status"]}</title>',f'<desc>Geometry SHA-256 {digest(m)}; grid spacing is {g} drawing units with origin {ox},{oy}.</desc>',f'<defs><clipPath id="floor">{shapes}</clipPath><mask id="floor-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="black"/><g fill="white">{shapes}</g><g fill="black">{holes}</g></mask><pattern id="grid" width="{step}" height="{step}" x="{pad+ox*s}" y="{pad+oy*s}" patternUnits="userSpaceOnUse"><path d="M {step} 0 H 0 V {step}" stroke="{grid}" stroke-width=".65" fill="none"/></pattern><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8 L8 0" stroke="{ink}" stroke-width=".6" opacity=".45"/></pattern><pattern id="paper" width="37" height="41" patternUnits="userSpaceOnUse"><circle cx="5" cy="8" r=".8" fill="{ink}" opacity=".12"/><circle cx="23" cy="29" r="1.1" fill="{ink}" opacity=".10"/></pattern></defs>',f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    if texture=='hatch': out.append(f'<rect width="{W}" height="{H}" fill="url(#hatch)"/>')
    if theme != "classic-blue": out.append(f'<g fill="none" stroke="{ink}" stroke-width="4" stroke-linejoin="round">{shapes}</g>')
    out.extend([f'<rect width="{W}" height="{H}" fill="{floor}" mask="url(#floor-mask)"/>',f'<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#floor-mask)"/>'])
    if texture=='paper': out.append(f'<rect width="{W}" height="{H}" fill="url(#paper)"/>')
    wall_ids = [(_wall_data(w)[2] or f'wall-{i+1}') for i,w in enumerate(m['walls'])]
    for i, wall in enumerate(m['walls']):
        a,b,_ = _wall_data(wall); length=math.dist(a,b); cuts=sorted([(d['offset']-d['width']/2,d['offset']+d['width']/2) for d in m.get('doors',[]) if d.get('wall_id')==wall_ids[i]])
        spans=[]; cursor=0
        for start,end in cuts:
            if start>cursor: spans.append((cursor,start))
            cursor=max(cursor,end)
        if cursor<length: spans.append((cursor,length))
        if not cuts: spans=[(0,length)]
        for start,end in spans:
            p=(_door_position(wall,start) if start else a); q=(_door_position(wall,end) if end<length else b); x,y=xy(p); u,v=xy(q);out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{ink}" stroke-width="{3 if theme=="classic-blue" else 4}" stroke-linecap="square"/>')
    for door in m.get('doors', []):
        x, y = xy(door['at']); angle = door.get('orientation', 0)
        opening = {'single': 'D', 'double': 'DD', 'locked': 'L', 'secret': 'S', None: 'D'}[door.get('opening')]
        out.append(f'<g transform="translate({x} {y}) rotate({angle})" fill="{floor}" stroke="{ink}" stroke-width="1.5"><rect x="-7" y="-3" width="14" height="6"/><text x="0" y="3" text-anchor="middle" font-size="6" fill="{ink}" stroke="none">{opening}</text></g>')
    def symbol(kind,x,y,angle=0): return f'<g transform="translate({x} {y}) rotate({angle})" color="{ink}" stroke="{ink}" stroke-width="1.5" fill="{floor}" stroke-linejoin="round">{SYMBOLS[kind]}</g>'
    for f in m['features']:
        x,y=xy(f['at']);out.append(symbol(f['kind'],x,y,f.get('angle',0)))
    for l in m['labels']:
        x,y=xy(l['at']);out.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="serif" font-size="17" font-weight="bold" fill="{ink}">{esc(l["text"])}</text>')
    if legend:
        out.append(f'<rect y="{H}" width="{W}" height="{extra}" fill="#ffffff"/><text x="{pad}" y="{H+17}" font-family="serif" font-size="13" fill="{ink}">REFEREE • {m["status"].upper()} • drawing grid</text>')
        for i,k in enumerate(kinds):
            x=pad+12+(i%cols)*(W-2*pad)/cols;y=H+35+(i//cols)*28
            out.append(symbol(k,x,y));out.append(f'<text x="{x+16}" y="{y+4}" font-family="sans-serif" font-size="10" fill="{ink}">{esc(k.replace("-"," "))}</text>')
        for i, door in enumerate(m.get('doors', [])):
            x=pad+12+(i%cols)*(W-2*pad)/cols;y=H+35+((len(kinds)+i)//cols)*28
            out.append(f'<text x="{x}" y="{y+4}" font-family="sans-serif" font-size="10" fill="{ink}">door: {esc(door.get("opening", "single"))}</text>')
    return '\n'.join(out+['</svg>'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('map',type=Path);p.add_argument('output',type=Path);p.add_argument('--theme',choices=THEMES,default='classic-blue');a=p.parse_args()
    m=json.loads(a.map.read_text(encoding='utf-8'));a.output.write_text(render(m,a.theme),encoding='utf-8')
if __name__=='__main__': main()
