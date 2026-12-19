"""Local, fixed-flatplan HTML publishing and final-PDF checks shared by the editions."""
import hashlib
import html
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

import pymupdf as pdf
from PIL import Image

from design_sample import band, folio, plain, FONTS
from publish_black_pyramid import chrome_pdf


def compact(text):
    return ''.join(plain(text).split())


class Copy(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.parts = []
        self.feed(markup)

    def handle_data(self, text):
        self.parts.append(text)


@dataclass
class Leaf:
    title: str
    markup: str
    span: tuple = ()
    handout: str = ''
    frames: tuple = ()
    anchor: str = ''


def spread(n, label, title, body, css='columns', art=''):
    return (f'<section class="page">{band(html.escape(label), html.escape(title), art)}'
            f'<div class="body {css}">{body}</div>{folio(n)}</section>')


def table(rows, style='fields'):
    return f'<table class="{style}">' + ''.join(
        '<tr>' + ''.join(f'<td>{v}</td>' for v in row) + '</tr>' for row in rows) + '</table>'


def document(leaves, theme):
    styles = '\n'.join(Path(__file__).with_name(f+'.css').read_text(encoding='utf8')
                       for f in ('design_sample', 'book'))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{styles}</style></head>'
            f'<body class="{theme}">' + ''.join(p.markup for p in leaves) + '</body></html>')


def exact(want, got, label):
    a, b = compact(want), compact(got)
    if a != b:
        pos = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise ValueError(f'{label} at {pos}: {a[pos:pos+36]!r} vs {b[pos:pos+36]!r} ({len(a)}/{len(b)})')


def check_page(page, leaf):
    """Compare every printed character in content-stream order, including editorial matter."""
    exact(''.join(Copy(leaf.markup).parts), page.get_text(), 'printed copy')
    if leaf.handout:
        exact(leaf.handout, page.get_text(), 'player allowlist')
    if compact(leaf.anchor or leaf.title) not in compact(page.get_text()):
        raise ValueError('bookmark heading missing')
    for word in page.get_text('words'):
        if pdf.Rect(word[:4]) not in pdf.Rect(24, 16, 588, 775):
            raise ValueError(f'outside safe area: {word}')
        if 747 < word[3] and word[1] < 748 and not leaf.handout and page.number > 0:
            raise ValueError(f'folio collision: {word}')
    if page.rect != pdf.Rect(0, 0, 612, 792):
        raise ValueError('incorrect trim')


def proofs(doc, folder, size=306):
    for start in range(0, len(doc), 9):
        sheet = Image.new('RGB', (3*(size+8), 3*(int(size*792/612)+8)), '#888888')
        for index in range(start, min(start+9, len(doc))):
            page = doc[index]
            raster = page.get_pixmap(matrix=pdf.Matrix(1.5, 1.5), alpha=False)
            raster.save(folder/f'p{index+1:02}.png')
            if index >= len(doc)-4:
                page.get_pixmap(dpi=300).save(folder/f'player-{index+5-len(doc)}.png')
            thumb = Image.frombytes('RGB', (raster.width, raster.height), raster.samples)
            thumb.thumbnail((size, 2*size), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (4+index%3*(size+8), 4+(index-start)//3*(thumb.height+8)))
        sheet.save(folder/f'sheet-{start//9}.png')


def export(folder, theme, leaves, raw, toc, map_check, extra_check):
    folder.mkdir(parents=True, exist_ok=False)
    source, large, final = folder/'book.html', folder/'press-pass.pdf', folder/f'Black-Pyramid-{theme}.pdf'
    source.write_text(document(leaves, theme), encoding='utf8')
    chrome_pdf(source, large)
    with pdf.open(large) as printed, pdf.open() as doc:
        if len(printed) != len(leaves):
            raise ValueError('page count changed')
        for i in range(len(printed)):
            page = doc.new_page(width=612, height=792)
            page.show_pdf_page(page.rect, printed, i)
        doc.set_toc(toc)
        doc.set_metadata(dict(title=leaves[0].title, author='R.J.H.A. Broekman / Tsyrfonalin Sa Innai'))
        doc.embfile_add('black_pyramid.txt', raw)
        doc.save(final, deflate=True, garbage=3)
    large.unlink()
    errors, checks, fonts = [], [], {}
    with pdf.open(final) as doc:
        if doc.get_toc() != toc or doc.embfile_get(0) != raw:
            raise ValueError('navigation or source attachment mismatch')
        for page, leaf in zip(doc, leaves):
            for font in page.get_fonts():
                fonts[font[0]] = font[3].split('+')[-1]
            try:
                check_page(page, leaf)
            except ValueError as exc:
                errors.append(f'{page.number+1}: {exc}')
            for frame in leaf.frames:
                checks.append(map_check(page, frame, errors))
        for key, font in fonts.items():
            if not doc.extract_font(key)[3] or not font.replace(' ', '').startswith((*FONTS, 'Consolas')):
                errors.append(f'unembedded or unexpected font {font}')
        extra_check(doc, errors)
        proofs(doc, folder)
    report = dict(passed=not errors, errors=errors, pages=len(leaves), fonts=sorted(set(fonts.values())),
                  pdf_sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
                  source_sha256=hashlib.sha256(raw).hexdigest(), maps=checks, bookmarks=toc,
                  flatplan=[(leaf.title, leaf.span) for leaf in leaves])
    (folder/'verification.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    if errors:
        raise ValueError('\n'.join(errors[:40]))
    print(final, report['pages'], report['pdf_sha256'])
