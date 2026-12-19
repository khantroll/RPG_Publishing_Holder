"""Build the private six-page v0.5.3 design sample from the verified manuscript.

Adventure passages are read by line number from the private manuscript, not stored here.
"""
import argparse, hashlib, html, json, random, re, zipfile
from pathlib import Path

import pymupdf
from PIL import Image

from publish_black_pyramid import chrome_pdf, source_tokens

SHA = 'a1c422ab23af901f69ff6e60b87fa13299f8c568c85b3042b13130ba02f26fd9'
PAGES = ['Cover', 'Keyed encounters', 'Floor 1 map', 'Monsters and NPCs', 'Player handout', 'Referee quick reference']
HEADINGS = ['The Black Pyramid', 'Floor 1, rooms 5 to 8', 'Floor 1', 'Monsters and NPCs', 'Dear Aldari,', 'Referee quick reference']
FONTS = ('BookmanOldStyle', 'PalatinoLinotype', 'FranklinGothic', 'LucidaHandwriting')
CELL, MAP_X, MAP_Y = 23.4, 36, 87.84  # points; matches .plate .map in the stylesheet
BLUE, DEEP = '#1f6f94', '#0f3a52'
esc = html.escape


def plain(text):
    return text.translate(str.maketrans('“”‘’', '""\'\''))


def smart(text):
    """Typographic quotes; foot and inch marks after digits stay straight."""
    text = re.sub(r"'(?=Till\b)", '’', text)
    text = re.sub(r'(^|[\s(])"', r'\1“', text)
    text = re.sub(r'(?<![\d\s])"|(?<=\d{3})"$', '”', text)
    text = re.sub(r"(^|[\s(“])'(?=\w)", r'\1‘', text)
    return re.sub(r"(?<=[A-Za-z.,!?)])'", '’', text)


def rules(text):
    """Escape, and embolden the dice and saving throws a referee scans for."""
    return re.sub(r'(\d+d\d+(?:\+\d+)?|ST vs\.? \w+)', r'<strong>\1</strong>', esc(smart(text), quote=False))


class Manuscript:
    def __init__(self, raw):
        if hashlib.sha256(raw).hexdigest() != SHA:
            raise ValueError('Unexpected manuscript revision')
        self.lines = raw.decode('utf-8').splitlines()

    def text(self, first, last=None):
        return ' '.join(' '.join(self.lines[first-1:last or first]).split())

    def html(self, first, last=None):
        return rules(self.text(first, last))

    def field(self, first, last=None):
        name, value = self.text(first, last).split(':', 1)
        return name.strip(), value.strip()


# --- Floor 1 plate -------------------------------------------------------------------------

def floor_grid(ms):
    rows = [line[1:] for line in ms.lines[1561:1576]]
    width = max(map(len, rows))
    return [row.ljust(width) for row in rows]


def floor_cells(rows, opening=()):
    """Cells that are floor. Every wall glyph is one solid cell, so doors sit inside walls.
    Blank cells reachable from the edge are outside, unless listed as a printed opening."""
    height, width = len(rows), len(rows[0])
    queue = [(x, y) for y in range(height) for x in range(width) if x in (0, width-1) or y in (0, height-1)]
    outside = set()
    while queue:
        x, y = queue.pop()
        if (x, y) in outside or (x, y) in opening or not (0 <= x < width and 0 <= y < height) or rows[y][x] != ' ':
            continue
        outside.add((x, y))
        queue += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
    return {(x, y) for y in range(height) for x in range(width) if rows[y][x] != '-' and (x, y) not in outside}


ENTRANCE = tuple((x, 14) for x in range(11, 17))  # room 1 is the "opening to the outside"


def door(x, y, glyph, c=CELL):
    inset, cx, cy = c*.17, x+c/2, y+c/2
    if glyph == '\\':
        mark = ''.join(f'<circle cx="{cx+side*c*.14:.2f}" cy="{cy:.2f}" r="{c*.065:.2f}" fill="{BLUE}"/>' for side in (-1, 1))
    else:
        mark = f'<path d="M{cx-c*.2:.2f} {cy:.2f}h{c*.4:.2f}" stroke="{BLUE}" stroke-width="{c*.11:.2f}"/>'
    return f'<rect x="{x+inset:.2f}" y="{y+inset:.2f}" width="{c-2*inset:.2f}" height="{c-2*inset:.2f}" fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>{mark}'


def floor_svg(rows, cells, c=CELL):
    w, h = len(rows[0])*c, len(rows)*c
    out = [f'<svg width="{w:.2f}pt" height="{h:.2f}pt" viewBox="0 0 {w:.2f} {h:.2f}" role="img" aria-label="Map of pyramid floor 1">']
    out += [f'<rect x="{x*c:.2f}" y="{y*c:.2f}" width="{c+.15:.2f}" height="{c+.15:.2f}" fill="#fff"/>' for x, y in sorted(cells)]
    lines = [f'M{x*c:.2f} {y*c:.2f}v{c:.2f}' for x, y in sorted(cells) if (x-1, y) in cells]
    lines += [f'M{x*c:.2f} {y*c:.2f}h{c:.2f}' for x, y in sorted(cells) if (x, y-1) in cells]
    out.append(f'<path d="{"".join(lines)}" stroke="#8fbdd0" stroke-width=".5" fill="none"/>')
    for x, y in sorted(cells):
        glyph, cx, cy = rows[y][x], (x+.5)*c, (y+.5)*c
        if glyph in '\\=':
            out.append(door(x*c, y*c, glyph, c))
        elif glyph.isdigit():
            out.append(f'<text x="{cx:.2f}" y="{cy+c*.3:.2f}" text-anchor="middle" font-family="Bookman Old Style" font-weight="700" font-size="{c*.86:.2f}" fill="{DEEP}">{glyph}</text>')
        elif glyph.isalpha():
            out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{c*.36:.2f}" fill="{BLUE}"/><text x="{cx:.2f}" y="{cy+c*.16:.2f}" text-anchor="middle" font-family="Label" font-size="{c*.5:.2f}" fill="#fff">{glyph}</text>')
    return ''.join(out)+'</svg>'


# --- Original artwork ----------------------------------------------------------------------

def cloaker(width):
    """A living cloak with two red eyes and a tail, as the manuscript describes."""
    return f'''<svg width="{width}pt" height="{width*.6:.1f}pt" viewBox="0 0 250 150" aria-hidden="true">
<path fill="#0b1014" d="M125 14C112 14 105 22 98 30 70 20 34 24 5 62 30 58 50 64 66 80 82 94 98 92 110 104 119 113 121 124 128 132 136 142 150 146 168 138 154 138 144 132 141 122 138 112 142 106 150 100 162 91 174 90 186 79 202 64 220 58 245 62 216 24 180 20 152 30 145 22 138 14 125 14Z"/>
<g fill="none" stroke="#7fa6b6" stroke-width="1.2" stroke-linecap="round" opacity=".7"><path d="M103 38C76 36 48 42 28 54M108 48C92 52 80 60 74 74M147 38c27-2 55 4 75 16M142 48c16 4 28 12 34 26M118 56c-4 14-4 26 0 40M132 56c4 14 4 26 0 40"/></g>
<path fill="#ef4a35" d="M108 33q8-4 13 4-9 2-13-4ZM142 33q-8-4-13 4 9 2 13-4Z"/></svg>'''


def cover_art():
    """Source proportions: 150 m tall, 75 m wide at the top, entrance about 5 m above the point."""
    r = random.Random(1992)
    stars = ''.join(f'<circle cx="{r.uniform(8, 604):.1f}" cy="{r.uniform(8, 400):.1f}" r="{r.choice((.5, .6, .8, 1.2))}" fill="#fff" opacity="{r.uniform(.35, .95):.2f}"/>' for _ in range(120))
    left, right, top, tip, ridge = 201, 411, 232, 652, 336
    def edge(y, x):
        return 306+(x-306)*(tip-y)/(tip-top)
    courses = ''.join(f'<path d="M{edge(y, left):.1f} {y}L{edge(y, ridge):.1f} {y+7*(tip-y)/(tip-top):.1f}L{edge(y, right):.1f} {y}"/>' for y in range(top+21, tip-14, 21))
    whirl = ''.join(f'<path d="M{306-w} {y}q{w} {h} {2*w} 0" opacity="{o}"/>' for w, y, h, o in ((96, 650, 26, .9), (78, 641, 22, .75), (62, 631, 17, .6), (44, 622, 12, .5), (112, 661, 27, .8)))
    party = ''.join(f'<g transform="translate({x} {y})"><circle cy="-8.2" r="1.7"/><path d="M-2.6 0 -1.7-6.4h3.4L2.6 0Z"/><path d="M{s} .5V-11" stroke="#1a1208" stroke-width=".8"/></g>' for x, y, s in ((112, 668, 3.6), (124, 671, -3.6), (135, 667, 3.4), (147, 672, 3.8), (159, 669, -3.4)))
    return f'''<svg width="612pt" height="792pt" viewBox="0 0 612 792" aria-hidden="true"><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2c41"/><stop offset=".5" stop-color="#1f6f94"/><stop offset=".86" stop-color="#e2b26b"/><stop offset="1" stop-color="#f6dca6"/></linearGradient>
<linearGradient id="lit" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a343b"/><stop offset="1" stop-color="#0c1013"/></linearGradient>
<linearGradient id="sand" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9bf7c"/><stop offset="1" stop-color="#c98f43"/></linearGradient></defs>
<rect width="612" height="630" fill="url(#sky)"/>{stars}<circle cx="474" cy="548" r="39" fill="#fbe9c2"/>
<path fill="#b98145" d="M0 618Q80 584 170 606T350 600 500 604 612 584V700H0Z"/>
<path fill="url(#sand)" d="M0 640Q120 610 250 636T470 630 612 620V792H0Z"/>
<path fill="#a36e30" opacity=".55" d="M306 655Q420 662 612 720V734Q430 690 306 655Z"/>
<path fill="url(#lit)" d="M{left} {top}L{ridge} {top+7}L306 {tip}Z"/><path fill="#05080a" d="M{ridge} {top+7}L{right} {top}L306 {tip}Z"/>
<g fill="none" stroke="#5c7887" stroke-width=".7" opacity=".7">{courses}</g>
<path d="M{left} {top}L{ridge} {top+7}L{right} {top}M{ridge} {top+7}L306 {tip}" fill="none" stroke="#9db9c6" stroke-width="1.1"/>
<g fill="none" stroke="#f0c67c" stroke-width="3.2"><path d="M249 291v44M249 303l17-9M249 319l17-9"/><path d="M286 293v44M274 306l24 20M298 306l-24 20"/></g>
<ellipse cx="306.6" cy="637" rx="2.6" ry="3.2" fill="#f6cf85"/><path fill="url(#sand)" d="M214 668Q270 640 306 648T404 668Q306 690 214 668Z"/>
<g fill="none" stroke="#fbe3b3" stroke-width="2">{whirl}</g><g fill="#1a1208">{party}</g></svg>'''


# --- Pages ---------------------------------------------------------------------------------

def folio(number):
    return f'<div class="folio label"><span>The Black Pyramid</span><span>{number}</span></div>'


def band(label, heading, extra=''):
    return f'<div class="band"><p class="label">{label}</p><h1>{heading}</h1>{extra}</div>'


def cover(ms):
    author = ms.text(7, 8).replace('Broekman ', 'Broekman</p><p>', 1)
    return f'''<section class="page cover">{cover_art()}<div class="title"><h1>The Black Pyramid <small>of the Ancient Cloakers</small></h1><p class="sub">{ms.html(4)}</p></div>
<div class="by"><p>{author}</p><p>{ms.html(10)}</p></div><p class="for label">For 4-6 characters of 8th level.<br>Not for sale. The complete adventure may be distributed freely.</p></section>'''


def room_heading(ms, line):
    number, title = re.match(r'(\d+)\)\s+(.*)', ms.text(line)).groups()
    return f'<div class="room"><b>{number}</b><h2>{esc(title)}</h2></div>'


def encounters(ms):
    def p(first, last=None):
        return f'<p>{ms.html(first, last)}</p>'
    writing, rest = re.match(r'(.*?--->")\s*(.*)', ms.text(545, 550)).groups()
    text = ''.join([
        room_heading(ms, 539), p(540, 544), f'<div class="board"><p>{rules(writing)}</p></div>', f'<p>{rules(rest)}</p>', p(551, 552),
        '<div class="board">', *(p(n) for n in range(553, 561)), '</div>',
        p(562, 563), f'<div class="answers">{p(565)}<p><i>{ms.html(566)}</i></p>{p(567)}</div>',
        p(569, 573), p(575, 577), p(579, 583),
        f'<aside class="item"><h3>{ms.html(586)}</h3>{p(588, 596)}{p(597, 600)}<p class="worth"><span>{ms.html(602)}</span> <span>{ms.html(603)}</span></p></aside>',
        room_heading(ms, 606), p(607, 610), room_heading(ms, 612), p(613, 621), room_heading(ms, 623), p(624, 633)])
    return f'<section class="page">{band("Keyed encounters", HEADINGS[1])}<div class="body columns">{text}</div>{folio(2)}</section>'


def plate(ms):
    def title(line):
        return esc(re.sub(r'^\d+\)\s+', '', ms.text(line)).rstrip('.'))
    def key(mark, text):
        return f'<li><b>{mark}</b><span>{text}</span></li>'
    def sign(glyph):
        return f'<svg width="13pt" height="13pt" viewBox="0 0 13 13">{door(0, 0, glyph, 13)}</svg>'
    rooms = key(1, 'Entrance room') + ''.join(key(n, title(line)) for n, line in ((2, 517), (3, 524), (5, 539), (6, 606), (7, 612)))
    rooms += key(8, f'{title(623)}, linked to room 10 on floor 2') + key(9, title(635))
    letters = key('5a', 'Blackboard') + key('7a', 'Splint armor with two-handed sword') + key('9a, b', 'Containers of green slime')
    rows = floor_grid(ms)
    return f'''<section class="page plate"><div class="head"><h1>{HEADINGS[2]}</h1><p class="label">40 x 30 m, the bottom of the pyramid</p></div><div class="map">{floor_svg(rows, floor_cells(rows, ENTRANCE))}</div><p class="entry label">Opening to the outside</p>
<div class="key"><section><h2>Rooms</h2><ul>{rooms}</ul></section><section><h2>Lettered features</h2><ul class="wide">{letters}</ul><p class="note">The manuscript draws letters a to d in room 6 but never explains them.</p></section>
<section><h2>Symbols</h2><ul>{key(sign(chr(92)), "Door with eyeholes")}{key(sign("="), "Door with latch, or cage door")}</ul><p class="note">Room 4 (buttons) has no number on the original map. Redrawn cell for cell from Appendix 4, whose scale conflicts with the stated 40 x 30 m, so none is given.</p></section></div>{folio(3)}</section>'''


def monsters(ms):
    ancient = [ms.field(n) for n in range(1296, 1311)]
    chief = [ms.field(1448, 1449)] + [ms.field(n) for n in range(1450, 1464)]
    if [f for f, _ in ancient] != [f for f, _ in chief]:
        raise ValueError('Stat fields differ between monsters')
    return [(field, a, c) for (field, a), (_, c) in zip(ancient, chief)]


def spell_levels(ms):
    """Read the manuscript's two-column spell list into one list per level."""
    levels, current = {}, {}
    for line in ms.lines[1410:1427]:
        for side, part in enumerate(re.split(r'\s{3,}', line.strip())):
            if part.startswith('Level'):
                current[side] = part.rstrip(':')
                levels[current[side]] = []
            elif part.startswith('-'):
                levels[current[side]].append(part[1:].strip())
    return dict(sorted(levels.items()))


def npc_lines(ms):
    scores, combat = [], []
    for line in ms.lines[1401:1407]:
        name, value, rest = re.match(r'(\w+):\s+(\d+)\s*(.*)', line).groups()
        scores.append((name, value))
        if rest:
            combat.append([part.strip() for part in rest.split(':', 1)])
    return scores, combat


STAT_NOTE = 'Its Wrap does 1d6+AT. The howl is on page 6. Other abilities are in Appendices 1 and 3.'


def statistics(ms):
    rows = ''.join(f'<tr><th>{esc(f)}</th><td>{esc(a, quote=False)}</td><td>{esc(c, quote=False)}</td></tr>' for f, a, c in monsters(ms))
    attacks = f'<div><h3>Ancient Cloaker attacks</h3><p>{ms.html(1314)[1:].strip()}</p><p>{ms.html(1315, 1318)[1:].strip()}</p></div><div><h3>Harming the Chief Cloaker</h3><p>{ms.html(1465, 1467)}</p><p><em>{STAT_NOTE}</em></p></div>'
    scores, combat = npc_lines(ms)
    scores = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in scores)
    combat = ''.join(f'<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in combat)
    spells = ''.join(f'<div><h4>{level}</h4>' + ''.join(f'<p{" class=cast" if "already" in s else ""}>{esc(s)}</p>' for s in names) + '</div>' for level, names in spell_levels(ms).items())
    art = f'<div class="creature">{cloaker(150)}</div>'
    return f'''<section class="page">{band("Appendices 1 to 3", HEADINGS[3], art)}<div class="body"><table class="versus">{rows}</table><div class="attacks">{attacks}</div>
<div class="npc"><header><h2>Knoedag</h2><p>{ms.html(1400)}</p></header><div class="core"><div><dl class="scores">{scores}</dl><table class="combat">{combat}</table></div><div class="spells">{spells}</div></div></div><p class="minor">{ms.html(288, 290)}</p></div>{folio(4)}</section>'''


def handout(ms):
    r = random.Random(319)
    corners, points = [(54, 58), (558, 58), (558, 736), (54, 736), (54, 58)], []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
        steps = max(abs(x1-x0), abs(y1-y0))//14
        points += [(x0+(x1-x0)*i/steps+r.uniform(-2.4, 2.4), y0+(y1-y0)*i/steps+r.uniform(-2.4, 2.4)) for i in range(steps)]
    sheet = 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in points)+'Z'
    folds = ''.join(f'<path d="M57 {y}H555" stroke="#b79a63" stroke-width=".8" opacity=".55"/><path d="M57 {y+1.4}H555" stroke="#fffdf4"/>' for y in (268, 506))
    def p(first, last=None, css=''):
        return f'<p class="{css}">{esc(smart(ms.text(first, last)), quote=False)}</p>'
    return f'''<section class="page prop"><svg width="612pt" height="792pt" viewBox="0 0 612 792" aria-hidden="true"><path d="{sheet}" transform="translate(3 4)" fill="#d8cdb4"/><path d="{sheet}" fill="#f8efd8" stroke="#a88a55" stroke-width=".9"/>{folds}</svg>
<div class="letter">{p(294, css="date")}{p(296)}{p(298, 300)}{p(302, 306)}{p(308, 310)}{p(312, css="sign")}{p(314)}</div><p class="credit label">From The Black Pyramid of the Ancient Cloakers by R.J.H.A. Broekman</p></section>'''


# Editorial referee facts, each with the manuscript lines it comes from; check_facts() tests every number.
ANCIENTS = [(14, 'Ancient Cloaker', ['50'], (794, 803)), (22, 'Ancient Cloaker among the cloaks', ['59'], (885, 892)),
            (23, 'Cloaker from the painting', ['none given'], (894, 922)),
            (24, 'Ancient Cloaker in the shadow', ['63'], (941, 951)), (24, 'Cloaker, attacks at once', ['39'], (941, 954)),
            (34, 'Ancient Cloaker, invisible', ['70'], (1140, 1187)), (40, 'Three Ancient Cloakers', ['70', '61', '42'], (1213, 1233)),
            (40, 'Chief Cloaker', ['93'], (1213, 1453))]
HAZARDS = [(9, 'Burning slime: ST vs poison or 1d4 hp a round. Also rooms 8, 10', (635, 640)),
           (11, 'Snake sigil: THAC0 9, ST vs spell or immobilized 1d4+12 days', (656, 672)),
           (11, 'Chest dart: 2d4 hp, ST vs poison for 1/2', (656, 688)),
           (11, 'Breaking the mirror: 5d4 hp (no ST) to those whose image it holds. System-Shock required', (656, 763)),
           (12, 'After 1d4+2 rounds, fall up: 3d6, then up to 2 spikes, THAC0 5, 1d4+1', (769, 785)),
           (13, 'Electric eel: 3-24', (787, 792)),
           (15, 'From the second wrong answer: ST vs Breath Weapon or blind 1d10 rounds', (805, 845)),
           (26, 'Tasting a jar or bowl: ST vs poison. Explosion: 2d8, ST vs wands for half', (966, 1003)),
           (28, 'Fire beam: 5d6, THAC0 8', (1045, 1054)), (30, 'Broken glass: 1d2 hp without strong shoes, Dexterity check', (1091, 1098)),
           (34, 'Acid pool: 2d4 hp a round', (1140, 1153)), (39, 'Acid pool: 3d4 hp a round, 1/2 with a save', (1271, 1273))]
HOWLS = [('Hold Person', '5 segments', 'One target, ST vs spell at -5', 'Held 5 rounds, 5 a day', 'Held 25 rounds, 5 a day', (1323, 1328), (1481, 1486)),
         ('Starball', '1 round', 'Stars roll to hit, ST vs spell for 1/2', '2d10 stars, 2d4 hp, THAC0 11, 3 a day', '5d8 stars, 2d4+2 hp, THAC0 7, 5 a day', (1330, 1338), (1488, 1496)),
         ('Deathhowl', '5 rounds', 'One target, ST vs deathmagic or turn to dust', 'If saved 5d10 hp, 1 a day', 'If saved 6d12 hp, 1 a day', (1340, 1351), (1498, 1509))]
ALWAYS = [('Doors', "Look into the two holes at 6' to open a normal door. It sets off a Fire Trap, 1d4+12. Doors at 12, 15, 31 and 35 have their own rules.", (506, 1190)),
          ('Rooms', '8 to 10 meters high and unlit unless stated.', (501, 504)),
          ('Contact', 'Spells that reach gods, planes or people outside have 3/4 of the normal chance. Die rolls shift 10% for the worse.', (472, 479)),
          ('Teleport', 'Not possible in or out through the outer layer.', (468, 470))]
LINKS = [((8, 1), (10, 2), (623, 654)), ((17, 2), (21, 3), (847, 883)), ((33, 3), (36, 4), (1134, 1240))]
KEYS = [('Room 18', 'The latch in the rubbish opens room 33.', (851, 1137)), ('Room 39', 'The key on the rope opens door 31.', (1106, 1275)),
        ('Room 9', 'The flag gives the order for touching the light beams in room 29:', (635, 1063))]


def check_facts(ms):
    number = re.compile(r'\d+(?:d\d+(?:\+\d+)?|/\d+)?')
    words = {'one': '1', 'once': '1', 'two': '2', 'three': '3'}
    claims = [(f'{room} {" ".join(hp)}', span) for room, _, hp, span in ANCIENTS] + [(f'{room} {text}', span) for room, text, span in HAZARDS]
    for _, cast, effect, ancient, chief, a, b in HOWLS:
        claims += [(f'{cast} {effect} {ancient}', a), (f'{cast} {effect} {chief}', b)]
    claims += [(text, span) for _, text, span in ALWAYS] + [(f'{a} {b}', span) for (a, _), (b, _), span in LINKS] + [(f'{a} {b}', span) for a, b, span in KEYS]
    checked = 0
    for text, (first, last) in claims:
        source = ms.text(first, last)
        known = set(number.findall(source)) | {words[w] for w in re.findall(r'\w+', source.lower()) if w in words}
        wanted = number.findall(text)
        if set(wanted)-known:
            raise ValueError(f'Not in manuscript lines {first}-{last}: {set(wanted)-known} ({text})')
        checked += len(wanted)
    return checked


def section_diagram():
    """The inverted pyramid in section, with its three teleport pairs."""
    bands = {4: (8, 46), 3: (54, 92), 2: (100, 138), 1: (146, 184)}
    out = []
    for floor, (y0, y1) in bands.items():
        a, b = 4+y0*.3, 4+y1*.3
        out.append(f'<path d="M{a:.1f} {y0}H{184-a:.1f}L{184-b:.1f} {y1}H{b:.1f}Z" fill="#e4eff4" stroke="{DEEP}"/><text x="{a+13:.1f}" y="{(y0+y1)/2+3.5}" font-family="Label" font-size="9.5" fill="{DEEP}">Floor {floor}</text>')
    for ((one, f1), (two, f2), _), x in zip(LINKS, (112, 86, 134)):
        y1, y2 = (sum(bands[f])/2 for f in (f1, f2))
        out.append(f'<path d="M{x} {y1}V{y2}" stroke="{BLUE}" stroke-width="2.4"/>')
        out += [f'<rect x="{x-10}" y="{y-10}" width="20" height="20" fill="{BLUE}"/><text x="{x}" y="{y+4}" text-anchor="middle" font-family="Bookman Old Style" font-weight="700" font-size="11" fill="#fff">{room}</text>' for room, y in ((one, y1), (two, y2))]
    return f'<svg width="184pt" height="190pt" viewBox="0 0 184 190" role="img" aria-label="Teleport pairs between floors">{"".join(out)}</svg>'


def quick(ms):
    colours = {'blue': '#2a63b8', 'yellow': '#f1cf3a', 'black': '#111', 'red': '#c8322b', 'green': '#2f8a4b'}
    flag = re.search(r'\w+(?:-\w+){5}', ms.text(644)).group().split('-')
    always = ''.join(f'<p><strong>{a}.</strong> {smart(b)}</p>' for a, b, _ in ALWAYS)
    keys = ''.join(f'<p><strong>{a}.</strong> {b}</p>' for a, b, _ in KEYS)
    foes = ''.join(f'<tr><td class="num">{room}</td><td>{name}</td><td class="hp-cell">{" ".join(f"<span class=hp>{h} <i></i></span>" for h in hp)}</td></tr>' for room, name, hp, _ in ANCIENTS)
    howls = ''.join(f'<tr><th>{name}</th>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>' for name, *cells, _, _ in HOWLS)
    hazards = ''.join(f'<tr><td class="num">{n}</td><td>{t}</td></tr>' for n, t, _ in HAZARDS)
    stripes = ''.join(f'<i style="background:{colours[c]}"></i>' for c in flag)
    return f'''<section class="page">{band("Added for this edition. The original text stays the authority.", HEADINGS[5])}<div class="body quick">
<div><section><h2>Teleport pairs</h2>{section_diagram()}<p style="margin-top:5pt">Both ways. Latched doors open out. Close the door to travel (room 8).</p></section><section><h2>What opens what</h2>{keys}<div class="flag">{stripes}</div><p>{", ".join(flag)}</p></section><section><h2>Always true inside</h2>{always}</section></div>
<div><section><h2>Cloakers by room</h2><table><thead><tr><th></th><th></th><th>Hit points and tracking space</th></tr></thead>{foes}</table></section>
<section><h2>The howl</h2><table class="howl"><thead><tr><th></th><th>Takes</th><th>Effect</th><th>Ancient</th><th>Chief</th></tr></thead>{howls}</table></section>
<section><h2>Hazards by room</h2><table>{hazards}</table></section></div></div>{folio(6)}</section>'''


def document(ms):
    css = Path(__file__).with_suffix('.css').read_text(encoding='utf-8')
    body = ''.join(page(ms) for page in (cover, encounters, plate, statistics, handout, quick))
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Black Pyramid: design sample</title><style>{css}</style></head><body>{body}</body></html>'


# --- Verification against the exported PDF --------------------------------------------------

def expected_text(ms):
    """Verbatim passages per page. Layout drops only ')' after room numbers, item rules, list dashes and stat colons."""
    def heading(line):
        return re.sub(r'^(\d+)\)', r'\1', ms.text(line))
    scores, combat = npc_lines(ms)
    flat = lambda pairs: ' '.join(' '.join(pair) for pair in pairs)
    spells = flat((level, *names) for level, names in spell_levels(ms).items())
    rooms = ' '.join([heading(539), ms.text(540, 583), ms.text(586, 603), heading(606), ms.text(607, 610), heading(612), ms.text(613, 621), heading(623), ms.text(624, 633)])
    return {1: [ms.text(4), ms.text(7, 8), ms.text(10)], 2: [rooms],
            4: [flat(monsters(ms)), ms.text(1314)[1:], ms.text(1315, 1318)[1:], ms.text(1465, 1467), ms.text(1400), flat(scores), flat(combat), spells, ms.text(288, 290)],
            5: [ms.text(294, 314)], 6: reference_text() + [ms.text(644).split()[0].replace('-', ', '), 'Both ways. Latched doors open out. Close the door to travel (room 8).', ' '.join(str(n) for pair in LINKS for n, _ in pair[:2])]}


def reference_text():
    """Editorial wording that must reach the printed quick reference."""
    rows = [f'{room} {name} {" ".join(hp)}' for room, name, hp, _ in ANCIENTS] + [f'{room} {text}' for room, text, _ in HAZARDS]
    return rows + [' '.join(row[:5]) for row in HOWLS] + [f'{a}. {b}' for a, b, _ in ALWAYS + KEYS]


def occurrences(wanted, available):
    return sum(available[i:i+len(wanted)] == wanted for i in range(len(available)-len(wanted)+1))


def map_errors(page, rows, cells):
    """Compare the printed page with the manuscript grid: every cell colour, label and door."""
    pix = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), alpha=False)
    words = [(w[4], (w[0]+w[2])/2, (w[1]+w[3])/2) for w in page.get_text('words')]
    errors = []
    for y, row in enumerate(rows):
        for x, glyph in enumerate(row):
            left, top = MAP_X+x*CELL, MAP_Y+y*CELL
            def darkest(fx, fy):
                return min(pix.pixel(int((left+CELL*fx)*4), int((top+CELL*fy)*4))[:3])
            if (darkest(.09, .09) > 235) != ((x, y) in cells):
                errors.append(f'map cell {x},{y} {glyph!r} has the wrong colour')
            if glyph.isalnum() and not any(t == glyph and left <= cx <= left+CELL and top <= cy <= top+CELL for t, cx, cy in words):
                errors.append(f'map label {glyph} missing at {x},{y}')
            frame = darkest(.5, .17) <= 200
            if glyph in '\\=' and (not frame or (darkest(.5, .5) <= 200) != (glyph == '=') or (darkest(.36, .5) > 200)):
                errors.append(f'map door {glyph!r} wrong at {x},{y}')
            if glyph == ' ' and (x, y) in cells and (frame or darkest(.5, .5) <= 200):
                errors.append(f'unexpected mark at {x},{y}')
    return errors


def heading_sizes(doc, heading):
    return {page.number+1: max((span['size'] for block in page.get_text('dict')['blocks'] for line in block.get('lines', [])
                                if plain(''.join(s['text'] for s in line['spans'])).strip() == heading for span in line['spans']), default=0) for page in doc}


def verify(doc, ms):
    if len(doc) != len(PAGES):
        return [f'{len(doc)} pages instead of {len(PAGES)}'], {}
    problems, passages = [], expected_text(ms)
    for number, texts in passages.items():
        available = source_tokens(plain(doc[number-1].get_text()))
        for text in texts:
            count = occurrences(source_tokens(plain(text)), available)
            if count != 1:
                problems.append(f'page {number}: passage {text[:30]!r} found {count} times')
    expected_letter = ms.text(294, 314) + ' From The Black Pyramid of the Ancient Cloakers by R.J.H.A. Broekman'
    if source_tokens(plain(doc[4].get_text())) != source_tokens(expected_letter):
        problems.append('Unexpected player text')
    for page in doc:
        safe = page.rect + (25, 20, -25, -18)
        problems += [f'page {page.number+1}: {w[4]!r} outside the safe area' for w in page.get_text('words') if pymupdf.Rect(w[:4]) not in safe]
    if [name for _, name, _ in doc.get_toc()] != PAGES:
        problems.append('bookmarks incomplete')
    for (_, name, target), heading in zip(doc.get_toc(), HEADINGS):
        sizes = heading_sizes(doc, heading)
        if max(sizes.values()) < 12 or max(sizes, key=sizes.get) != target:
            problems.append(f'bookmark {name} points to {target}; heading sizes by page {sizes}')
    rows = floor_grid(ms)
    problems += map_errors(doc[2], rows, floor_cells(rows, ENTRANCE))
    fonts = sorted({re.sub(r'^\w+\+', '', font[3]) for page in doc for font in page.get_fonts()})
    problems += [f'unexpected font {f}' for f in fonts if not f.replace(' ', '').startswith(FONTS)]
    problems += [f'referee wording on the handout: {w}' for w in {'referee', 'DM', 'THAC0', 'ST'} & set(source_tokens(doc[4].get_text()))]
    return problems, {'passages_matched': sum(map(len, passages.values())), 'map_cells_checked': sum(map(len, rows)), 'reference_numbers_found_in_cited_lines': check_facts(ms), 'fonts': fonts}


def build(manuscript, out):
    raw = manuscript.read_bytes()
    ms = Manuscript(raw)
    out.mkdir(parents=True, exist_ok=False)
    source, printed, pdf = out/'design-sample.html', out/'printed.pdf', out/'Black-Pyramid-design-sample.pdf'
    source.write_text(document(ms), encoding='utf-8')
    chrome_pdf(source, printed)
    with pymupdf.open(printed) as large, pymupdf.open() as doc:
        for i in range(len(large)):
            page = doc.new_page(width=612, height=792)
            page.show_pdf_page(page.rect, large, i)
        doc.set_toc([[1, name, i] for i, name in enumerate(PAGES[:len(doc)], 1)])
        doc.set_metadata({'title': 'The Black Pyramid of the Ancient Cloakers: design sample', 'author': 'R.J.H.A. Broekman'})
        doc.embfile_add('black_pyramid.txt', raw)  # the author's terms: the text travels complete
        doc.save(pdf, deflate=True, garbage=3)
    printed.unlink()
    sheet = Image.new('RGB', (1590, 1380), '#777')
    with pymupdf.open(pdf) as doc:
        problems, evidence = verify(doc, ms)
        for i, page in enumerate(doc):
            name = PAGES[i] if i < len(PAGES) else 'extra'
            png = out/f'{i+1:02}-{name.lower().replace(" ", "-")}.png'
            page.get_pixmap(dpi=300, alpha=False).save(png)
            with Image.open(png) as image:
                sheet.paste(image.convert('RGB').resize((510, 660), Image.Resampling.LANCZOS), (15+i % 3*525, 20+i//3*680))
    sheet.save(out/'overview.png')
    report = {'pass': not problems, 'problems': problems, **evidence, 'source_sha256': SHA, 'pdf_sha256': hashlib.sha256(pdf.read_bytes()).hexdigest()}
    (out/'verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    if problems:
        raise RuntimeError(f'Design sample rejected, {len(problems)} problems:\n'+'\n'.join(problems[:20]))
    with zipfile.ZipFile(out/'design-sample.zip', 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in out.iterdir() if p.suffix != '.zip'):
            archive.write(path, path.name)
        archive.writestr('black_pyramid.txt', raw)
    print(pdf, evidence)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manuscript', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    build(args.manuscript, args.out)
