"""Build one private edition from the approved sample and a reconciled map collection."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'geometry'))
import source_plates as maps
import design_sample as ds
from ornaments import engraving
from book import Leaf, Copy, compact, exact, export, spread, table, pdf
from design_sample import esc, rules

ROOMS = [515,517,524,528,539,606,612,623,635,650,656,769,787,794,805,None,847,851,862,867,
         882,885,894,941,956,966,1011,1045,1056,1091,1106,1111,1134,1140,1189,1239,1242,1265,1271,1213]
KEY = {line:n for n,line in enumerate(ROOMS,1) if line}
FLOORS = [range(1,10), range(10,21), [*range(21,36),40], range(36,40)]
# Each start ends just before the next. These boundaries are also the copy audit.
PLAN = [
    (1,'The Black Pyramid of the Ancient Cloakers',''),
    (14,'Preface','front'),
    (125,'Origins and history',''),
    (208,'At the Iron Stomach','dense'),
    (292,'The missing wizard','loose'),
    (368,'Rooms of the Iron Stomach Inn','inn'),
    (435,'The desert approach','loose'),
    (499,'Entrance and cages','loose'),
    (539,ds.HEADINGS[1],'sample'),
    (635,'The flag and the study',''),
    (705,'The mirror',''),
    (769,'The sealed passage','dense'),
    (851,'The prison and the painting',''),
    (928,'The laboratory',''),
    (1011,'The circle and the bridge',''),
    (1091,'Prisoners and the latch',''),
    (1158,'The rescue and the Chief',''),
    (1237,'The key in the acid','loose'),
    (1290,'Ancient Cloaker','dense'),
    (1353,'Recovery and abilities','loose'),
    (1398,'Knoedag','mage'),
    (1442,'Chief Cloaker','dense'),
    (1511,'The Chief’s powers','loose'),
    (1558,'Appendix 4: Maps','atlas'),
]
HEADS = {14,96,139,197,208,210,262,292,318,323,333,341,352,435,482,499,648,706,880,1075,
         1237,1290,1312,1323,1330,1340,1366,1387,1398,1409,1442,1469,1481,1488,1498,1523,1546}
STATS = {288,802,892,928,950,953,1039,1100,1102,1104,1129,1132,1173,1184,1186,1232,1235}
BOX = {34,264,335,468,512,642,757,839,998,1168,1465}
BREAK = {221,225,266,269,272,280,455,485,494,531,545,679,816,823,830,833,837,911,1160,1254,
         1315,1319,1374,1376,1472,1476,1531,1533}
GRIDS = {343:345,531:534,911:914,975:981,985:990,1296:1310,1402:1407,1411:1427,1448:1463}
CREDIT = 'From The Black Pyramid of the Ancient Cloakers by R.J.H.A. Broekman'


def components(ms, a, b):
    out = []
    i = a
    while i <= b:
        line = ms.text(i)
        if not line or re.fullmatch('-{4,}', line):
            i += 1
            continue
        if i in KEY:
            num, title = line.split(' ',1)
            out.append(f'<div class="room"><b>{num.rstrip(")")}</b><h2>{rules(title)}</h2></div>')
        elif i in HEADS:
            out.append(f'<h3>{rules(line)}</h3>')
        elif i in (68,494,740):
            end = {68:81,494:498,740:753}[i]
            if i == 68:
                body = ' '.join(l.strip('= ') for l in ms.lines[70:80])
                out.append('<aside class="cue"><h3>Disclaimer:</h3>'+rules(body)+'</aside>')
            else:
                text = '\n'.join(ms.lines[i-1:end])
                out.append(f'<pre class="{"figure" if i==494 else "matrix"}">{esc(text)}</pre>')
            i = end
        elif i in GRIDS:
            rows = []
            for j in range(i, GRIDS[i]+1):
                if not ms.text(j) or j == 1449:
                    continue
                raw = ms.lines[j-1].strip()
                if j == 1448:
                    raw += ' '+ms.text(1449)
                if i in (1296,1448,531,911):
                    k,v = raw.split(':',1)
                    cells = [k+':',v]
                else:
                    cells = re.split(r'\s{2,}',raw)
                rows.append([rules(v) for v in cells])
            out.append(table(rows))
            i = GRIDS[i]
        elif i == 103:
            out.append('<h3>'+rules(line)+'</h3>')
        elif i in (813,819,828,832,835):
            end = {813:815,819:822,828:829,832:832,835:836}[i]
            finish = {813:817,819:826,828:830,832:833,835:837}[i]
            poem = '<br>'.join(ms.html(n) for n in range(i,end+1))
            out.append(f'<div class="verse"><i>{poem}</i><p><b>{ms.html(end+1,finish)}</b></p></div>')
            i = finish
        else:
            start = i
            while (i < b and ms.text(i+1) and i+1 not in KEY and i+1 not in HEADS|BREAK
                   and i+1 not in GRIDS and not ms.text(i+1).startswith(('- ', '---','==='))
                   and not re.match(r'^\([a-h]\)',ms.text(i+1))):
                i += 1
            text = ms.html(start, i)
            if start in (221,1160):
                out.append(f'<blockquote>{text}</blockquote>')
            else:
                style = ('stat' if start in STATS else 'cue' if start in BOX else
                         'term' if start in (105,110,114,121,123) else '')
                if start == 57:
                    text = '<br>'.join(ms.html(j) for j in range(start,i+1))
                out.append(f'<p class="{style}">{text}</p>')
        i += 1
    return ''.join(out)


def copy_expected(ms, a, b):
    """Normalize only typeset ASCII furniture and punctuation replaced by number badges."""
    parts = []
    for i in range(a,b+1):
        line = ms.text(i).strip('\x1a')
        if i in KEY:
            line = re.sub(r'^(\d+)\)',r'\1',line)
        if 68 <= i <= 81:
            line = line.strip('= ')
        if i < 1558 and i not in range(368,435) and i != 495 and re.fullmatch('-{4,}',line):
            continue
        parts.append(line)
    return ' '.join(parts)


def originals(ms, inn):
    spans = ([(368,390),(391,414),(415,425),(426,434)] if inn else
             [(1558,1578),(1579,1598),(1599,1623),(1624,1653)])
    articles = []
    for first,last in spans:
        title = ms.html(first)
        text = '\n'.join(ms.lines[first:last]).strip('\n')
        if first==1624:
            text = '\n'.join(ms.lines[first:1638]).strip('\n')+'\n\n'+re.sub(r' {5,}','   ','\n'.join(ms.lines[1640:1653]))
        articles.append(f'<article><h2>{title}</h2><pre>{esc(text)}</pre></article>')
    return ''.join(articles)


def prop_pages(ms):
    letter = ds.handout(ms)
    yield Leaf('Letter to Aldari', letter, handout=ms.text(294,314)+' '+CREDIT, anchor='Dear Aldari,')
    date = ms.text(325).split(' (')[0]
    note = ms.text(666,668).split('"')[1].strip()
    fields = table([[rules(x) for x in re.split(r'\s{2,}',ms.lines[i-1])] for i in (343,344,345)])
    for name, body, allowed, anchor in [
        ('Diary',f'<p class="date">{rules(date)}</p><p>{ms.html(327,331)}</p>',date+' '+ms.text(327,331),date),
        ('Teleportation scroll',f'<h2>{ms.html(341)}</h2>{fields}<p>{ms.html(347,348)}</p>',ms.text(341,348),ms.text(341)),
        ('Study note',f'<p>{rules(note)}</p>',note,'Day 3307.')]:
        markup = letter.split('<div class="letter">')[0].replace('page prop','page prop short')
        markup += f'<div class="letter">{body}</div><p class="credit label">{CREDIT}</p></section>'
        yield Leaf(name,markup,handout=allowed+' '+CREDIT,anchor=anchor)


def source_leaf(ms, i, n):
    a,title,style = PLAN[i]
    b = PLAN[i+1][0]-1 if i+1<len(PLAN) else 1654
    span = (a,b)
    if i == 0:
        return Leaf(title,ds.cover(ms),span)
    if style == 'sample':
        markup = ds.encounters(ms).replace(ds.folio(2),ds.folio(n))
        body = markup.split('class="body columns">')[1].split('<div class="folio')[0]
    else:
        body = originals(ms,style=='inn') if style in ('inn','atlas') else components(ms,a,b)
        layout = 'ledger '+style if style in ('inn','atlas') else 'columns flow '+style
        label = ('Original diagrams' if style in ('inn','atlas') else 'Author’s introduction' if a<208
                 else 'The Iron Stomach Inn' if a<435 else 'The black pyramid' if a<499
                 else 'Floor 1' if a<635 else 'Floors 1 and 2' if a==635 else 'Floor 2' if a<851
                 else 'Floors 2 and 3' if a==851 else 'Floor 3' if a<1237 else 'Floor 4' if a<1290
                 else 'Bestiary and characters')
        art = '<div class="creature">'+ds.cloaker(135)+'</div>' if a in (125,1290,1442,1511) else ''
        markup = spread(n,label,title,body,layout,art)
    exact(copy_expected(ms,a,b),''.join(Copy(body).parts),str(span))
    markup = markup.replace(ds.folio(n),engraving(a)+ds.folio(n))
    return Leaf(title,markup,span)


def locate(leaves,line):
    return next(n for n,p in enumerate(leaves,1) if p.span and p.span[0]<=line<=p.span[1])


def frame(directory, theme, name, x, y, width):
    data = json.loads((directory/f'{name}.json').read_text(encoding='utf8'))
    height = width*data['height']/data['width']
    svg = (directory/f'{name}-{theme}-plate.svg').read_text(encoding='utf8')
    return (f'<div class="inset" style="left:{x}pt;top:{y}pt;width:{width}pt;height:{height}pt">{svg}</div>',
            (data, theme, x, y, width/data['width']))


def atlas(ms, leaves, directory, theme):
    def get(name,x,y,w):
        return frame(directory, theme, name, x,y,w)
    for n, specs, desc in [
        (1,[('inn-ground',46,104,520),('inn-first',46,351,520)],
         [('Ground floor','Dark bars mark tables. The bar is a, stairs are b. Short wall marks also serve as accents.'),
          ('First floor','Rooms 1 to 6 sleep three. Rooms 7 to 11 sleep six. Aldari has 3 and the adventurers have 10.')]),
        (2,[('inn-room-10',60,166,270),('inn-room-3',372,166,180)],
         [('Room 10','The party’s room. The loose board is x. A plus marks the table and w marks the window. Dark bars follow the original bed marks.'),
          ('Room 3','Aldari’s room. The same plan serves rooms 1 to 6. The larger plan at left serves rooms 7 to 11. Both door slashes are shown as openings.')])]:
        title = ['The Iron Stomach Inn','Guest rooms'][n-1]
        images, frames = zip(*(get(*spec) for spec in specs))
        parts = [f'<div><h2>{a}</h2><p>{b}</p></div>' for a,b in desc]
        content = ''.join(images)
        if n==1:
            content += ''.join(f'<div class="insetcopy" style="top:{y}pt;grid-template-columns:150pt 1fr"><h2>{a}</h2><p>{b}</p></div>' for y,(a,b) in zip([277,525],desc))
        else:
            content += f'<div class="insetcopy" style="top:407pt">{"".join(parts)}</div>'
        content += f'<div class="index" style="top:625pt"><h2>Reading the plans</h2><p>Slashed squares mark doors. The drawings retain the author’s spacing. No scale is given. See the original plans on page {locate(leaves,368)}.</p></div>'
        yield Leaf(title,f'<section class="page plate"><div class="head"><h1>{title}</h1><p class="label">Referee plan &nbsp; / &nbsp; {n}</p></div>{content}{ds.folio(len(leaves)+1)}</section>',frames=frames)
    notes = [
        'The buttons at 4 have no printed number. Letters a to d in 6 have no stated meaning. The paired marks at 2 and 3 denote the cage doors described in the text.',
        '16 marks the barrier in 15. The pool edge at 13a and the features at 14a and 14b have no matching letters in those rooms. The diamond marks the secret door.',
        '26 and 29 have no printed numbers. The text names b in 24 and g and h in 34, but the plan does not mark them there. The twin marks at 35 follow the diagram. See the golden door rules.',
        'The key hangs at 39b over the pool at 39a. The text links the key to 31 on floor 3. The dotted marks indicate a special area.']
    for floor, keys in enumerate(FLOORS,1):
        title = f'Floor {floor}'
        image, meta = get(f'floor-{floor}',37,91,538)
        if floor==1:
            image += '<p class="opening label">Opening to the outside</p>'
        items = []
        for k in keys:
            line = ROOMS[k-1] or 840
            name = {1:'Entrance',16:'Barrier in 15'}.get(k,ms.text(line).split(' ',1)[-1].rstrip('.'))
            items.append(f'<li><b>{k}</b><span>{rules(name)}</span><em>{locate(leaves,line)}</em></li>')
        idx = f'<div class="index"><h2>Room key &nbsp; / &nbsp; text pages</h2><ul>{"".join(items)}</ul><p>{notes[floor-1]}</p>'
        idx += '<p class="legend">Two dots: eyeholes &nbsp; / &nbsp; Bar: latch &nbsp; / &nbsp; Solid lozenge: darkness &nbsp; / &nbsp; Dot: special area &nbsp; / &nbsp; No measured scale</p></div>'
        yield Leaf(title,f'<section class="page plate"><div class="head"><h1>{title}</h1><p class="label">Pyramid &nbsp; / &nbsp; Referee plan</p></div>{image}{idx}{ds.folio(len(leaves)+1)}</section>',frames=(meta,))


def build_pages(ms, folder, theme):
    leaves = [source_leaf(ms,0,1),Leaf('Contents','')]
    for i in range(1,len(PLAN)):
        leaves.append(source_leaf(ms,i,len(leaves)+1))
    leaves.extend(atlas(ms,leaves,folder,theme))
    n = len(leaves)+1
    stats = ds.statistics(ms).replace(ds.folio(4),ds.folio(n)).replace('page 6.',f'page {n+1}.')
    leaves.append(Leaf(ds.HEADINGS[3],stats))
    leaves.append(Leaf(ds.HEADINGS[5],ds.quick(ms).replace(ds.folio(6),ds.folio(n+1))))
    leaves.extend(prop_pages(ms))
    left,right = '',''
    for j,p in enumerate(leaves,1):
        if j in (1,2):
            continue
        row = f'<div class="locator"><span>{esc(p.title)}</span><b>{j}</b></div>'
        if j <= 20:
            left += row
        else:
            right += row
    body = f'''<div><h2>Adventure</h2>{left}<aside><h2>At the table</h2>
<p>Choose the plan for the floor. Each key pairs the room number with its text page. The inn has its own numbering.</p>
<p>Use the final four sheets only when the characters receive them. Give players the individual images. The book includes the referee’s answers.</p></aside></div>
<div><h2>Appendices and play aids</h2>{right}<aside><h2>About this edition</h2>
<p>The text, original plans and rules belong to the author. Headings, navigation, redraws, summaries and handout layouts are editorial additions. The illustrations are new interpretations. The cover runes are invented.</p>
<p>The original map scale conflicts with the floor dimensions. The drawings preserve the source cells. Consult the manuscript for exceptions to the quick rules.</p>
<p>Keep the complete text and credits together. No charge is permitted.</p></aside></div>'''
    leaves[1].markup = spread(2,'Referee edition   /   '+theme.replace('-',' ').title(),'Contents',body,'overview')
    if theme!='classic-blue':
        for p in leaves:
            def recolor(m):
                code = m[0]
                r,g,b = bytes.fromhex(code[1:])
                v = round(.299*r+.587*g+.114*b)
                if theme=='monochrome':
                    return '#'+('%02x'%v)*3
                return '#%02x%02x%02x'%(min(255,int(v*1.18)),int(v*.93),int(v*.67))
            p.markup = re.sub(r'#[0-9a-fA-F]{6}\b',recolor,p.markup) if not p.frames and (theme=='monochrome' or p.title!=ds.HEADINGS[5]) else p.markup
    return leaves


def map_check(page, frame, errors):
    data,theme,x0,y0,c = frame
    name = data['id']
    pix = page.get_pixmap(matrix=pdf.Matrix(4,4))
    paper = bytes.fromhex(maps.PALETTE[theme][1][1:])
    defects = []
    characters = [(ch['c'],ch['bbox']) for block in page.get_text('rawdict')['blocks']
                  for line in block.get('lines',[]) for span in line['spans'] for ch in span['chars']]
    for y,row in enumerate(data['rows']):
        for x,g in enumerate(row):
            def light(u,v):
                pixel = pix.pixel(round((x0+(x+u)*c)*4),round((y0+(y+v)*c)*4))
                return max(abs(a-b) for a,b in zip(pixel,paper))<40
            outside = name=='floor-3' and y>=20 and x>=9
            wall = g in '-|' or outside
            if light(.10,.10)==wall:
                defects.append((x,y,'surface'))
            if wall:
                continue
            door = g in ('/\\' if name.startswith('inn') else '\\=s')
            if door:
                if light(.5,.17) or (not name.startswith('inn') and light(.36,.5)) or light(.5,.5)!=(g=='\\' and name.startswith('floor')):
                    defects.append((x,y,'door'))
                if g in '=s' and light(.5,.35)!=(g=='='):
                    defects.append((x,y,'hardware'))
            elif g==' ':
                if not light(.5,.5) or not light(.5,.17):
                    defects.append((x,y,'stray mark'))
            elif g in '=.+"':
                if g!='+' and light(.5,.5):
                    defects.append((x,y,'feature'))
            if (g.isalnum() or g=='+') and not door:
                if not any(t==g and abs((l+r)/2-x0-(x+.5)*c)<.55*c and abs((u+v)/2-y0-(y+.5)*c)<.5*c
                           for t,(l,u,r,v) in characters):
                    defects.append((x,y,'label'))
    if defects:
        errors.append(f'{name} {len(defects)}: {defects[:4]}')
    return dict(name=name, cells=data['height']*data['width'], doors=len(data['doors']), defects=defects)


def navigation(ms, leaves, directory):
    toc = []
    if len(KEY)!=39 or sorted(KEY.values())!=[i for i in range(1,41) if i!=16]:
        raise ValueError('key count or duplicate')
    for floor, numbers in enumerate(FLOORS,1):
        data = json.loads((directory/f'floor-{floor}.json').read_text(encoding='utf8'))
        if sorted(int(l['text']) for l in data['labels'])!=sorted(set(numbers)-{4,26,29}):
            raise ValueError(f'Floor {floor} reconciliation failed')
    for n,leaf in enumerate(leaves,1):
        toc.append([1,leaf.title,n])
        if leaf.span:
            for line,k in sorted(KEY.items()):
                if leaf.span[0]<=line<=leaf.span[1]:
                    if not re.match(fr'^{k}\)? ',ms.text(line)):
                        raise ValueError('wrong room heading')
                    toc.append([2,f'{k}   '+ms.text(line).split(' ',1)[1],n])
    return toc


def run(src, directory, out, theme):
    raw = src.read_bytes()
    ms = ds.Manuscript(raw)
    for name in maps.MAPS:
        data = maps.trace(ms.lines,name,ds.SHA)
        if data != json.loads((directory/f'{name}.json').read_text(encoding='utf8')):
            raise ValueError('stale geometry')
        if maps.plate(data,theme) != (directory/f'{name}-{theme}-plate.svg').read_text(encoding='utf8'):
            raise ValueError('stale plate')
    leaves = build_pages(ms,directory,theme)
    toc = navigation(ms,leaves,directory)
    def check(doc, errors):
        for level,title,page in doc.get_toc():
            if level==2 and compact(title) not in compact(doc[page-1].get_text()):
                errors.append(f'wrong key at {page}: {title}')
        if not compact(doc[0].get_text()).startswith(compact(ms.text(1,10))):
            errors.append('cover credits')
        ds.check_facts(ms)
        for text in ds.expected_text(ms)[6]:
            if compact(text) not in compact(doc[-5].get_text()):
                errors.append(f'quick reference: {text}')
        if ms.text(644).split()[0] not in ms.text(1062):
            errors.append('flag sequence mismatch')
    export(out,theme,leaves,raw,toc,map_check,check)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('maps',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('theme',choices=maps.PALETTE)
    args = parser.parse_args()
    if not args.maps.exists():
        maps.prepare(ds.Manuscript(args.source.read_bytes()),ds.SHA,args.maps)
    run(args.source,args.maps,args.output,args.theme)
