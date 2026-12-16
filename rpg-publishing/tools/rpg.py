"""Deterministic RPG publishing preview; no network or game rules dependencies."""
import argparse, hashlib, html, json, re
from pathlib import Path


def import_ascii(source, map_id):
    rows = source.splitlines()
    if not rows or not any(row.strip() for row in rows):
        raise ValueError('Empty map')
    if any('\t' in row for row in rows):
        raise ValueError('Tabs require explicit transcription')
    labels = [{'id': m.group(), 'x': m.start(), 'y': y} for y,row in enumerate(rows) for m in re.finditer(r'[0-9]+', row)]
    return {'schema_version': 1, 'id': map_id, 'source_sha256': hashlib.sha256(source.encode()).hexdigest(),
            'source_text': source, 'rows': rows, 'width': max(map(len,rows)), 'height': len(rows),
            'labels': labels, 'geometry_status': 'glyph-transcription', 'scale': None,
            'visibility': 'referee-only', 'wall_segments': [], 'doors': []}


def validate_map(data):
    expected = import_ascii(data['source_text'], data['id'])
    errors = [k+' differs from transcription' for k in ('source_sha256','rows','width','height','labels') if data.get(k)!=expected[k]]
    ids = [x['id'] for x in expected['labels']]
    if len(ids)!=len(set(ids)): errors.append('Duplicate room label')
    return errors


def render_svg(data, style='classic'):
    if validate_map(data): raise ValueError('Map transcription validation failed')
    if style not in ('classic','mono'): raise ValueError('Unknown style')
    ink = '#174d85' if style=='classic' else '#222222'
    muted = '#6e8dad' if style=='classic' else '#666666'
    rows=data['rows']; w=data['width']; h=data['height']; dx=24; dy=24; pad=24
    def char(x,y): return rows[y][x] if 0<=y<h and 0<=x<len(rows[y]) else ' '
    def center(x,y): return pad+x*dx+dx/2,pad+y*dy+dy/2
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w*dx+2*pad} {h*dy+2*pad}">', '<rect width="100%" height="100%" fill="white"/>']
    wall='-\\=s'; seen=set()
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c not in wall: continue
            px,py=center(x,y)
            for nx,ny in ((x+1,y),(x,y+1)):
                if char(nx,ny) in wall:
                    qx,qy=center(nx,ny)
                    parts.append(f'<path d="M {px} {py} L {qx} {qy}" stroke="{ink}" stroke-width="3.2" fill="none"/>')
            if c=='-': parts.append(f'<circle cx="{px}" cy="{py}" r="1.7" fill="{ink}"/>')
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            px,py=center(x,y)
            if c in '\\=s':
                parts.append(f'<rect x="{px-8}" y="{py-8}" width="16" height="16" rx="2" fill="white" stroke="{ink}" stroke-width="1.5"/>')
                parts.append(f'<text x="{px}" y="{py+4}" font-family="sans-serif" font-size="12" text-anchor="middle" fill="{ink}">{html.escape(c)}</text>')
            elif c in '."':
                parts.append(f'<circle cx="{px}" cy="{py}" r="{3 if c==chr(34) else 2}" fill="{muted}" opacity=".65"/>')
                if c=='"': parts.append(f'<circle cx="{px+5}" cy="{py-5}" r="1.5" fill="{muted}"/>')
            elif c.isalpha():
                parts.append(f'<text x="{px}" y="{py+4}" font-size="13" font-family="sans-serif" font-weight="bold" text-anchor="middle" fill="{muted}">{html.escape(c)}</text>')
            elif c not in wall and c!=' ' and not c.isdigit():
                parts.append(f'<text x="{px}" y="{py+4}" font-size="12" text-anchor="middle" fill="{muted}">{html.escape(c)}</text>')
    for label in data['labels']:
        px,py=center(label['x']+(len(label['id'])-1)/2,label['y'])
        parts.append(f'<circle cx="{px}" cy="{py}" r="10.5" fill="white" stroke="{ink}" stroke-width="1.2"/><text x="{px}" y="{py+4.6}" text-anchor="middle" font-family="sans-serif" font-size="13" font-weight="bold" fill="{ink}">{label["id"]}</text>')
    return '\n'.join(parts+['</svg>'])


def validate_adventure(data):
    ids=[r['id'] for r in data['encounters']]; known=set(ids); issues=[]
    if len(ids)!=len(known): issues.append('Duplicate encounter ID')
    mapped=[r for m in data['maps'] for r in m['room_ids']]
    if len(mapped)!=len(set(mapped)): issues.append('Duplicate scoped map ID')
    for r in sorted(set(mapped)-known): issues.append('Map-only ID: '+r)
    for r in sorted(known-set(mapped)): issues.append('Unmapped encounter: '+r)
    for edge in data['dependencies']:
        for k in ('from','to'):
            if edge[k] not in known: issues.append('Unknown dependency endpoint: '+edge[k])
    return issues


def export_scene(data):
    if data.get('geometry_status')!='reviewed' or not data.get('review_evidence'):
        raise ValueError('Reviewed geometry and evidence required')
    if not data.get('player_art_approved') or not data.get('player_image'):
        raise ValueError('Explicit player-art approval and image required')
    if not isinstance(data.get('grid_px'),(int,float)) or data['grid_px']<=0: raise ValueError('Positive grid size required')
    w,h=data['image_width'],data['image_height']
    if not (w>0 and h>0): raise ValueError('Invalid image dimensions')
    def segments(items):
        for item in items:
            if len(item)!=4 or not all(isinstance(v,(int,float)) for v in item): raise ValueError('Invalid segment')
            x1,y1,x2,y2=item
            if not(0<=x1<=w and 0<=x2<=w and 0<=y1<=h and 0<=y2<=h) or (x1,y1)==(x2,y2): raise ValueError('Invalid segment bounds')
        return items
    return {'format':'asc-neutral-scene-v1','image':data['player_image'],'width':w,'height':h,'grid_px':data['grid_px'], 'walls':segments(data['wall_segments']), 'doors':segments(data['doors'])}


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('import-ascii','render-map','validate-adventure','export-scene'):
        s=sub.add_parser(cmd);s.add_argument('input',type=Path);s.add_argument('output',type=Path)
        if cmd=='import-ascii':s.add_argument('--id',required=True)
        if cmd=='render-map':s.add_argument('--style',choices=['classic','mono'],default='classic')
    a=p.parse_args(); raw=a.input.read_text(encoding='utf-8')
    if a.cmd=='import-ascii': out=import_ascii(raw,a.id)
    else:
        data=json.loads(raw)
        if a.cmd=='render-map':out=render_svg(data,a.style)
        elif a.cmd=='validate-adventure':out={'issues':validate_adventure(data),'reachability_tested':False}
        else:out=export_scene(data)
    a.output.write_text(out if isinstance(out,str) else json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__': main()
