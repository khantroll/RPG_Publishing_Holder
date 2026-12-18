"""Deterministic geometric referee maps; no external assets or network."""
import argparse, copy, hashlib, html, json, math
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
THEMES = json.loads((ASSETS / 'themes.json').read_text(encoding='utf-8'))
SYMBOLS = json.loads((ASSETS / 'symbols.json').read_text(encoding='utf-8'))
SYMBOL_VARIANTS = json.loads((ASSETS / 'symbol_variants.json').read_text(encoding='utf-8'))

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def normalize_winding(map_data):
    """Return a copy with CCW outer rings and CW hole rings."""
    normalized = copy.deepcopy(map_data)
    for region in normalized.get('regions', []):
        if region.get('kind') != 'polygon':
            continue
        if _ring_area(region['points']) < 0:
            region['points'].reverse()
        for hole in region.get('holes', []):
            if _ring_area(hole) > 0:
                hole.reverse()
    return normalized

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
    try:
        from boolean import available as exact_geometry_available, union_regions
        if exact_geometry_available(): union_regions(m)
    except ImportError:
        pass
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
        legacy_type = door.get('opening')
        door_type = door.get('type', 'single' if legacy_type in (None, 'locked') else legacy_type)
        if door_type not in ('single', 'double', 'secret'):
            raise ValueError('Invalid door opening')
        if 'type' in door and legacy_type is not None and legacy_type not in ('single', 'double', 'secret'):
            raise ValueError('Door type/opening conflict')
        state = door.get('state', 'locked' if legacy_type == 'locked' else 'closed')
        if state not in ('open', 'closed', 'locked'): raise ValueError('Invalid door state')
        _provenance(door.get('provenance'), 'Door')
        if 'wall_id' in door:
            if door['wall_id'] not in wall_ids: raise ValueError('Door references unknown wall')
            if not number(door.get('offset')) or not number(door.get('width')) or door['offset'] < 0 or door['width'] <= 0: raise ValueError('Invalid door interval')
            wall = m['walls'][wall_ids.index(door['wall_id'])]; a,b,_ = _wall_data(wall); length = math.dist(a,b)
            if door['offset'] - door['width']/2 < 0 or door['offset'] + door['width']/2 > length: raise ValueError('Door opening outside wall')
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
        door_type = door.get('type') or door.get('opening')
        if door_type != 'secret' and len(regions) == 2:
            result[regions[0]].add(regions[1]); result[regions[1]].add(regions[0])
    return {key: sorted(value) for key, value in result.items()}


def physically_validated_adjacency(m):
    """Return only door adjacencies whose center is covered by both wall regions.

    This is deliberately separate from ``adjacency``: declared links are not
    promoted to physical connectivity merely because their endpoints exist.
    Exact coverage uses optional Shapely in the RC environment.
    """
    validate(m)
    try:
        from shapely.geometry import Point, Polygon
    except ImportError as exc:
        raise RuntimeError('Physical connectivity checks require optional Shapely') from exc
    geometries = {}
    for i, region in enumerate(m['regions']):
        rid = region.get('id', f'region-{i+1}')
        if region['kind'] == 'polygon': geometries[rid] = Polygon(region['points'], region.get('holes', []))
        else:
            from shapely.geometry import Point as ShapelyPoint
            geometries[rid] = ShapelyPoint(region['center']).buffer(region['radius'], quad_segs=32)
    walls = {(_wall_data(w)[2] or f'wall-{i+1}'): w for i, w in enumerate(m['walls'])}
    result = {rid: set() for rid in geometries}
    for door in m.get('doors', []):
        wall = walls.get(door.get('wall_id')); regions = wall.get('regions', []) if isinstance(wall, dict) else []
        if door.get('type', door.get('opening')) == 'secret' or len(regions) != 2: continue
        point = Point(door['at'])
        if all(geometries[rid].covers(point) for rid in regions):
            result[regions[0]].add(regions[1]); result[regions[1]].add(regions[0])
    return {key: sorted(value) for key, value in result.items()}

def render(m, theme='classic-blue', legend=True):
    m = normalize_winding(m)
    validate(m)
    if theme not in THEMES:
        raise ValueError(f'Unknown theme: {theme}')
    style = THEMES[theme]; w, h, g = m['width'], m['height'], m['grid']; s = 32; pad = 28
    esc = html.escape; title = esc(m['title']); bg = style['background']; floor = style['floor']; ink = style['ink']; grid = style['grid']
    presentation = m.get('presentation', {}); kinds = sorted({f['kind'] for f in m['features']})
    door_legend = sorted({(d.get('type') or ('single' if d.get('opening') in (None, 'locked') else d.get('opening')), d.get('state', 'locked' if d.get('opening') == 'locked' else 'closed')) for d in m.get('doors', [])})
    indicators = int(bool(presentation.get('north_arrow') and presentation.get('north_evidence'))) + int(bool(presentation.get('scale_bar')))
    items = kinds + [f'door: {a} ({b})' for a, b in door_legend]
    W = w*s + 2*pad; H = h*s + 2*pad; cols = max(1, int(W // 150)); rows = math.ceil(len(items) / cols) if items else 0
    extra = (44 + rows*26 + indicators*20) if legend else 0
    def xy(p): return (pad+p[0]*s, pad+p[1]*s)
    def shape(r):
        if r['kind'] == 'circle':
            x, y = xy(r['center']); return f'<circle cx="{x}" cy="{y}" r="{r["radius"]*s}"/>'
        return '<polygon points="'+' '.join(f'{x},{y}' for x,y in map(xy,r['points']))+'"/>'
    def ring_path(points):
        pts = [xy(p) for p in points]; return 'M '+' L '.join(f'{x:g},{y:g}' for x,y in pts)+' Z'
    clip_geometry = []
    for region in m['regions']:
        if region['kind'] == 'circle': clip_geometry.append(shape(region))
        else:
            # normalize_winding leaves outer rings CCW and holes CW; retain
            # that opposite winding for the nonzero clip rule. SVG forbids <g>
            # inside clipPath: browsers then clip everything away, CairoSVG doesn't.
            rings = [region['points']] + region.get('holes', [])
            clip_geometry.append(f'<path fill-rule="nonzero" clip-rule="nonzero" d="{" ".join(ring_path(ring) for ring in rings)}"/>')
    shapes = ''.join(map(shape, m['regions'])); clip_geometry = ''.join(clip_geometry); step = g*s; ox, oy = m.get('grid_origin', [0, 0])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+extra}" viewBox="0 0 {W} {H+extra}">', f'<title>{title} — {esc(theme)} referee {m["status"]}</title>', f'<desc>Geometry SHA-256 {digest(m)}; theme is presentation only; grid spacing is {g} with origin {ox},{oy}.</desc>', f'<defs><clipPath id="floor">{clip_geometry}</clipPath><pattern id="grid" width="{step}" height="{step}" x="{pad+ox*s}" y="{pad+oy*s}" patternUnits="userSpaceOnUse"><path d="M {step} 0 H 0 V {step}" stroke="{grid}" stroke-width="{style["grid_width"]}" opacity="{style["grid_opacity"]}" fill="none"/></pattern><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8 L8 0 M0 0 L8 8" stroke="{ink}" stroke-width=".6" opacity=".35"/></pattern><pattern id="paper" width="37" height="41" patternUnits="userSpaceOnUse"><circle cx="5" cy="8" r=".8" fill="{ink}" opacity=".12"/><circle cx="23" cy="29" r="1.1" fill="{ink}" opacity=".10"/></pattern><pattern id="technical" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M0 0H16M0 0V16" stroke="{grid}" stroke-width=".5" opacity=".35"/></pattern></defs>', f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    if style['texture'] in ('hatch', 'crosshatch'): out.append(f'<rect width="{W}" height="{H}" fill="url(#hatch)"/>')
    if style['texture'] == 'paper': out.append(f'<rect width="{W}" height="{H}" fill="url(#paper)"/>')
    if style['texture'] == 'technical': out.append(f'<rect width="{W}" height="{H}" fill="url(#technical)"/>')
    out.append(f'<rect width="{W}" height="{H}" fill="{floor}" clip-path="url(#floor)"/>')
    if style['grid_visible']: out.append(f'<rect width="{W}" height="{H}" fill="url(#grid)" clip-path="url(#floor)"/>')
    if style['outline_width']: out.append(f'<g fill="none" stroke="{ink}" stroke-width="{style["outline_width"]}" stroke-linejoin="round">{shapes}</g>')
    wall_ids = [(_wall_data(wall)[2] or f'wall-{i+1}') for i, wall in enumerate(m['walls'])]
    for i, wall in enumerate(m['walls']):
        a, b, _ = _wall_data(wall); length = math.dist(a, b); cuts = [(opening['start'], opening['end']) for opening in wall.get('openings', [])] if isinstance(wall, dict) else []
        cuts += [(d['offset']-d['width']/2, d['offset']+d['width']/2) for d in m.get('doors', []) if d.get('wall_id') == wall_ids[i]]; cuts = sorted(cuts)
        spans = []; cursor = 0
        for start, end in cuts:
            if start > cursor: spans.append((cursor, start))
            cursor = max(cursor, end)
        if cursor < length: spans.append((cursor, length))
        if not cuts: spans = [(0, length)]
        for start, end in spans:
            p = _door_position(wall, start) if start else a; q = _door_position(wall, end) if end < length else b; x, y = xy(p); u, v = xy(q)
            out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{ink}" stroke-width="{style["wall_width"]}" stroke-linecap="square"/>')
    for door in m.get('doors', []):
        x, y = xy(door['at']); angle = door.get('orientation', 0); door_type = door.get('type') or ('single' if door.get('opening') in (None, 'locked') else door.get('opening')); state = door.get('state', 'locked' if door.get('opening') == 'locked' else 'closed'); width = door.get('width', .5) * s; fill = floor if state != 'open' else 'none'; dash = ' stroke-dasharray="2,2"' if state == 'open' else ''
        marker = '<circle cx="0" cy="0" r="2" fill="currentColor" stroke="none"/>' if state == 'locked' else ''
        out.append(f'<g transform="translate({x} {y}) rotate({angle + 90:g})" data-door-type="{html.escape(door_type)}" data-door-state="{html.escape(state)}" fill="{fill}" stroke="{ink}" stroke-width="1.5"{dash}><rect x="{-width/2:g}" y="-3" width="{width:g}" height="6"/>{marker}</g>')
    def symbol(kind, x, y, angle=0):
        scale = style['symbol_scale']; variant = style.get('symbol_variant', 'classic'); graphic = SYMBOL_VARIANTS.get(variant, {}).get(kind, SYMBOLS[kind]); return f'<g data-symbol="{html.escape(kind)}" data-symbol-variant="{html.escape(variant)}" transform="translate({x} {y}) rotate({angle}) scale({scale})" color="{ink}" stroke="{ink}" stroke-width="1.5" fill="{floor}" stroke-linejoin="round">{graphic}</g>'
    for feature in m['features']:
        x, y = xy(feature['at']); out.append(symbol(feature['kind'], x, y, feature.get('angle', 0)))
    for label in m['labels']:
        x, y = xy(label['at']); out.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="{esc(style["label_family"])}" font-size="{style["label_size"]}" font-weight="{style["label_weight"]}" fill="{ink}">{esc(label["text"])}</text>')
    if presentation.get('north_arrow') and presentation.get('north_evidence'):
        nx, ny = W-pad-20, pad+20; out.append(f'<g data-indicator="north" transform="translate({nx} {ny})" stroke="{style["north_color"]}" fill="none"><path d="M0 15 L0 -15 M0 -15 L-5 -5 M0 -15 L5 -5" stroke-width="2"/><text x="8" y="-8" font-family="Arial" font-size="12" fill="{style["north_color"]}" stroke="none">N</text></g>')
    if presentation.get('scale_bar'):
        bar = presentation['scale_bar']; units_per_grid = m.get('scale', {}).get('units_per_grid', 1) if isinstance(m.get('scale'), dict) else 1; bx, by = pad, H-pad/2; out.append(f'<g data-indicator="scale" stroke="{ink}" fill="none"><path d="M{bx} {by} H{bx+bar/units_per_grid*g*s}" stroke-width="3"/><text x="{bx}" y="{by-6}" font-family="Arial" font-size="11" fill="{ink}" stroke="none">{esc(str(bar))} {esc(m.get("scale", {}).get("unit", "grid units") if isinstance(m.get("scale"), dict) else "grid units")}</text></g>')
    if legend:
        out.append(f'<rect y="{H}" width="{W}" height="{extra}" fill="{style["legend_fill"]}"/>'); out.append(f'<rect y="{H}" width="{W}" height="26" fill="{style["legend_header"]}"/>'); out.append(f'<text x="{pad}" y="{H+18}" font-family="{esc(style["label_family"])}" font-size="13" font-weight="bold" fill="{style["legend_fill"]}">{esc(m["title"])} • {esc(theme)} • {m["status"].upper()}</text>')
        for i, item in enumerate(items):
            x = pad+12+(i%cols)*(W-2*pad)/cols; y = H+42+(i//cols)*30
            if i < len(kinds):
                out.append(symbol(kinds[i], x, y)); out.append(f'<text x="{x+20}" y="{y+4}" font-family="Arial" font-size="10" fill="{ink}">{esc(kinds[i].replace("-", " "))}</text>')
            else:
                door_type, door_state = door_legend[i-len(kinds)]
                door_width = 14 if door_type == 'single' else 20
                door_dash = ' stroke-dasharray="2,2"' if door_state == 'open' else ''
                lock_mark = '<circle cx="0" cy="0" r="1.5" fill="currentColor" stroke="none"/>' if door_state == 'locked' else ''
                secret_mark = '<path d="M-3 0 L0 -3 L3 0 L0 3 Z" fill="none"/>' if door_type == 'secret' else ''
                out.append(f'<g transform="translate({x} {y})" data-legend-door="{html.escape(door_type)}" data-door-state="{html.escape(door_state)}" stroke="{ink}" fill="{style["legend_fill"]}" stroke-width="1.4"{door_dash}><rect x="{-door_width/2:g}" y="-3" width="{door_width:g}" height="6"/>{lock_mark}{secret_mark}</g>')
                out.append(f'<text x="{x+24}" y="{y+4}" font-family="Arial" font-size="10" fill="{ink}">{esc(item)}</text>')
    if style['border']: out.append(f'<rect x="1" y="1" width="{W-2}" height="{H+extra-2}" fill="none" stroke="{ink}" stroke-width="1"/>')
    return '\n'.join(out+['</svg>'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('map',type=Path);p.add_argument('output',type=Path);p.add_argument('--theme',choices=THEMES,default='classic-blue');a=p.parse_args()
    m=json.loads(a.map.read_text(encoding='utf-8'));a.output.write_text(render(m,a.theme),encoding='utf-8')
if __name__=='__main__': main()
