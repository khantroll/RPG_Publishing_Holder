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


def validate(m, check_label_collisions=True):
    if not isinstance(m, dict): raise ValueError('Map must be an object')
    if m.get('schema_version')!=1 or m.get('status') not in ('draft','reviewed') or not m.get('source'):
        raise ValueError('Version, status and source required')
    for key in ('width', 'height', 'grid', 'regions', 'walls', 'features', 'labels'):
        if key not in m: raise ValueError(f'Missing map field: {key}')
    w,h,g=m['width'],m['height'],m['grid']
    if not all(number(v) and v>0 for v in (w,h,g)) or max(w,h)>1000 or g<.25: raise ValueError('Invalid map dimensions/grid')
    def point(p):
        if len(p)!=2 or not all(number(v) for v in p) or not(0<=p[0]<=w and 0<=p[1]<=h): raise ValueError('Point outside map')
    def polygon(p):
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
    for r in m['regions']:
        if not isinstance(r, dict) or 'kind' not in r: raise ValueError('Invalid region')
        _provenance(r.get('provenance'), 'Region')
        if r['kind']=='polygon':
            polygon(r['points'])
            for hole in r.get('holes', []): polygon(hole)
        elif r['kind']=='circle':
            point(r['center']); x,y=r['center']; rad=r['radius']
            if not number(rad) or not 0<rad<=min(x,y,w-x,h-y): raise ValueError('Invalid circle')
        else: raise ValueError('Unknown region')
    for wall in m['walls']:
        a,b = _segment(wall)
        point(a);point(b)
        if a==b: raise ValueError('Zero-length wall')
        _provenance(wall.get('provenance') if isinstance(wall, dict) else None, 'Wall')
    for door in m.get('doors', []):
        if not isinstance(door, dict) or 'at' not in door: raise ValueError('Invalid door')
        point(door['at']); _orientation(door.get('orientation'))
        if door.get('opening') not in (None, 'single', 'double', 'locked', 'secret'):
            raise ValueError('Invalid door opening')
        _provenance(door.get('provenance'), 'Door')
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
    return True

def render(m,theme='classic-blue',legend=True):
    validate(m)
    bg,floor,ink,grid,texture=THEMES[theme]; w,h,g=m['width'],m['height'],m['grid']; s=32; pad=22
    esc=html.escape; title=esc(m['title']); kinds=sorted({f['kind'] for f in m['features']}); W=w*s+2*pad; H=h*s+2*pad; cols=max(1,int(W//125)); extra=(math.ceil(len(kinds)/cols)*28+36) if legend else 0
    def xy(p): return (pad+p[0]*s,pad+p[1]*s)
    def shape(r):
        if r['kind']=='circle':
            x,y=xy(r['center']);return f'<circle cx="{x}" cy="{y}" r="{r["radius"]*s}"/>'
        return '<polygon points="'+' '.join(f'{x},{y}' for x,y in map(xy,r['points']))+'"/>'
    shapes=''.join(map(shape,m['regions'])); step=g*s
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+extra}" viewBox="0 0 {W} {H+extra}">',f'<title>{title} — referee {m["status"]}</title>',f'<desc>Geometry SHA-256 {digest(m)}; grid is a drawing grid unless scale is separately confirmed.</desc>',f'<defs><clipPath id="floor">{shapes}</clipPath><pattern id="grid" width="{step}" height="{step}" x="{pad}" y="{pad}" patternUnits="userSpaceOnUse"><path d="M {step} 0 H 0 V {step}" stroke="{grid}" stroke-width=".65" fill="none"/></pattern><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8 L8 0" stroke="{ink}" stroke-width=".6" opacity=".45"/></pattern><pattern id="paper" width="37" height="41" patternUnits="userSpaceOnUse"><circle cx="5" cy="8" r=".8" fill="{ink}" opacity=".12"/><circle cx="23" cy="29" r="1.1" fill="{ink}" opacity=".10"/></pattern></defs>',f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    if texture=='hatch': out.append(f'<rect width="{W}" height="{H}" fill="url(#hatch)"/>')
    if theme != "classic-blue": out.append(f'<g fill="{floor}" stroke="{ink}" stroke-width="4" stroke-linejoin="round">{shapes}</g>')
    out.extend([f'<g fill="{floor}">{shapes}</g>',f'<rect width="{W}" height="{H}" fill="url(#grid)" clip-path="url(#floor)"/>'])
    if texture=='paper': out.append(f'<rect width="{W}" height="{H}" fill="url(#paper)"/>')
    for wall in m['walls']:
        a,b = _segment(wall)
        x,y=xy(a); u,v=xy(b);out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{ink}" stroke-width="{3 if theme=="classic-blue" else 4}" stroke-linecap="square"/>')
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
    return '\n'.join(out+['</svg>'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('map',type=Path);p.add_argument('output',type=Path);p.add_argument('--theme',choices=THEMES,default='classic-blue');a=p.parse_args()
    m=json.loads(a.map.read_text(encoding='utf-8'));a.output.write_text(render(m,a.theme),encoding='utf-8')
if __name__=='__main__': main()
