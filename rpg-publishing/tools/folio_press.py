"""Small local book compiler for trusted, self-contained HTML page masters.

Content import, design, and editorial decisions belong to the private project.
"""
import hashlib
import io
import json
import re
import subprocess
import tempfile
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

import pymupdf as pdf
from PIL import Image, ImageChops, ImageStat


def digest(data):
    return hashlib.sha256(data).hexdigest()


def flat(text):
    return ''.join(text.split())


def compare(a, b):
    """Preserve every non-whitespace character, including punctuation and case."""
    x, y = flat(a), flat(b)
    if x == y:
        return None
    i = next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
    return dict(offset=i, expected=x[i:i+28], found=y[i:i+28], lengths=[len(x), len(y)])


class Text(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.parts = []
        self.feed(markup)
        self.close()

    def handle_data(self, data):
        self.parts.append(data)


def visible(markup):
    return ''.join(Text(markup).parts)


def trace(image):
    """Transcribe an opaque indexed drawing as exact, editable horizontal runs."""
    im = image.convert('RGB')
    if not im.getcolors(256):
        raise ValueError('Use a palette drawing of at most 256 colors')
    w, h = im.size
    paths = {}
    pixels = im.load()
    for y in range(h):
        x = 0
        while x < w:
            color = pixels[x, y]
            end = x+1
            while end < w and pixels[end, y] == color:
                end += 1
            if color != (255,255,255):
                paths.setdefault(color, []).append(f'M{x} {y}h{end-x}v1H{x}Z')
            x = end
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">',
           '<rect width="100%" height="100%" fill="white"/>']
    for color, runs in paths.items():
        for i in range(0,len(runs),1000):
            svg.append(f'<path fill="#{bytes(color).hex()}" d="{"".join(runs[i:i+1000])}"/>')
    return ''.join(svg)+'</svg>'


def reconstruct(image, dest):
    import cairosvg
    dest = Path(dest)
    svg = trace(image)
    png = cairosvg.svg2png(bytestring=svg.encode())
    with Image.open(io.BytesIO(png)) as check:
        if check.convert('RGB').tobytes() != image.convert('RGB').tobytes() or check.size != image.size:
            raise ValueError('SVG round-trip changed map pixels')
    dest.with_suffix('.svg').write_text(svg, encoding='utf8')
    dest.with_suffix('.png').write_bytes(png)
    return digest(png)


@dataclass
class Page:
    title: str
    html: str
    anchor: str
    # One occurrence per label, destination is a 1-based page number.
    links: tuple = ()
    # A unique subheading in the page, paired with its outline title.
    children: tuple = ()
    maps: tuple = ()
    player: str = ''


def print_local(chrome, source, output):
    """Use a fresh file and isolated print profile. Never reuse a previous PDF."""
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        args = [str(chrome), '--headless=new', '--disable-gpu', '--disable-extensions',
                '--disable-background-networking', '--disable-javascript', '--no-pdf-header-footer',
                '--no-first-run', f'--user-data-dir={temp}', f'--print-to-pdf={output.resolve()}',
                source.resolve().as_uri()]
        proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic()+100
            while time.monotonic() < deadline:
                try:
                    with output.open('rb') as f:
                        f.seek(max(0, output.stat().st_size-1024))
                        if f.read().rstrip().endswith(b'%%EOF'):
                            return
                except (PermissionError, FileNotFoundError):
                    pass
                if proc.poll() is not None:
                    raise RuntimeError(f'No complete print output, exit {proc.returncode}')
                time.sleep(.15)
            raise TimeoutError('No complete print output')
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=20)


def location(page, label):
    hits = page.search_for(label)
    if len(hits) != 1:
        raise ValueError(f'page {page.number+1}: {label!r} has {len(hits)} link targets')
    return hits[0]


def compile_book(pages, css, folder, name, author, chrome):
    folder = Path(folder)
    source, printed, final = folder/'book.html',folder/'print.pdf',folder/(name+'.pdf')
    source.write_text('<!doctype html><html lang="en"><meta charset="UTF-8"><style>'+css+
                      '</style><body>'+''.join(p.html for p in pages)+'</body></html>',encoding='utf8')
    print_local(chrome,source,printed)
    toc, errors = [], []
    with pdf.open(printed) as press, pdf.open() as doc:
        if len(press)!=len(pages):
            raise ValueError(f'pagination: {len(press)} vs {len(pages)}')
        for i, item in enumerate(pages):
            p = doc.new_page(width=612,height=792)
            p.show_pdf_page(p.rect,press,i)
            toc.append([1,item.title,i+1])
            for label, heading in item.children:
                toc.append([2,label,i+1])
        for i,item in enumerate(pages):
            for label, target in item.links:
                if not 1 <= target <= len(doc):
                    raise ValueError('Invalid page reference')
                try:
                    doc[i].insert_link(dict(kind=pdf.LINK_GOTO, **{'from':location(doc[i],label)},
                                            page=target-1,to=pdf.Point(0,0)))
                except ValueError as exc:
                    errors.append(str(exc))
        doc.set_toc(toc)
        doc.set_metadata(dict(title=pages[0].title, author=author))
        doc.save(final, garbage=4, deflate=True)
    printed.unlink()
    return audit(final,pages,toc,errors)


def map_check(page, files, errors):
    images = list(page.get_image_info(xrefs=True))
    checks = []
    for path in files:
        with Image.open(path) as im:
            ref = im.convert('RGB')
        for index, img in enumerate(images):
            if (img['width'],img['height']) != ref.size or not img['xref']:
                continue
            pix = pdf.Pixmap(page.parent, img['xref'])
            if pix.n != 3 or pix.samples != ref.tobytes():
                continue
            rect = pdf.Rect(img['bbox'])
            if rect.is_empty or rect not in page.rect or abs(rect.width/rect.height-ref.width/ref.height)>.005:
                continue
            pix = page.get_pixmap(matrix=pdf.Matrix(4,4),clip=rect)
            seen = Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            delta = ImageChops.difference(seen.resize(ref.size,Image.Resampling.BOX),ref)
            mean = max(ImageStat.Stat(delta).mean)
            checks.append(dict(file=path.name,mean_error=round(mean,3),ppi=round(72*ref.width/rect.width)))
            # A white overlay can score very well on mostly empty line drawings.
            # Require a clear improvement over blank paper as well as low error.
            ink = max(255-channel for channel in ImageStat.Stat(ref).mean)
            if mean>28 or mean>=ink*0.65:
                errors.append(f'page {page.number+1}: printed map mismatch {path.name}')
            images.pop(index)
            break
        else:
            errors.append(f'page {page.number+1}: missing or changed map {path.name}')
    return checks


def audit(final,pages,toc,errors):
    folder = final.parent
    previews = folder/'previews'
    previews.mkdir()
    fonts, records = {}, []
    sheet = Image.new('RGB',(4*326,((len(pages)+3)//4)*416),'#a0998c')
    with pdf.open(final) as doc:
        if doc.get_toc()!=toc or len(doc)!=len(pages):
            errors.append('bookmarks or page count changed')
        for i,(p,item) in enumerate(zip(doc,pages)):
            text = p.get_text()
            mismatch = compare(visible(item.html), text)
            if mismatch:
                errors.append(f'page {i+1} copy: {mismatch}')
            for label in [item.anchor]+[h for _,h in item.children]:
                if flat(label) not in flat(text):
                    errors.append(f'page {i+1}: missing anchor {label}')
            if item.player and (compare(item.player,text) or p.get_links()):
                errors.append(f'page {i+1}: unexpected player content')
            links = p.get_links()
            if len(links)!=len(item.links):
                errors.append(f'page {i+1}: link count')
            for label,target in item.links:
                if not any(l.get('page')==target-1 and any(rect.intersects(l['from']) for rect in p.search_for(label)) for l in links):
                    errors.append(f'page {i+1}: invalid destination for {label}')
            for font in p.get_fonts():
                fonts[font[0]]=font[3].split('+')[-1]
            unsafe = [w[4] for w in p.get_text('words') if pdf.Rect(w[:4]) not in pdf.Rect(23,19,589,774)]
            if unsafe or '\ufffd' in text or not text.strip() or p.rect!=pdf.Rect(0,0,612,792):
                errors.append(f'page {i+1}: unsafe text/size {unsafe[:5]}')
            checks = map_check(p,item.maps,errors)
            pix = p.get_pixmap(dpi=144)
            pix.save(previews/f'{i+1:02}.png')
            im = Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            sheet.paste(im.resize((306,396),Image.Resampling.LANCZOS),(10+(i%4)*326,10+(i//4)*416))
            if item.player:
                p.get_pixmap(dpi=300).save(folder/f'handout-{i+1}.png')
            records.append(dict(page=i+1,title=item.title,characters=len(flat(text)),links=len(links),maps=checks))
        for xref,font in fonts.items():
            if not doc.extract_font(xref)[3]:
                errors.append('unembedded '+font)
    sheet.save(folder/'contact.png')
    report = dict(passed=not errors,errors=errors,sha256=digest(final.read_bytes()),
                  fonts=sorted(set(fonts.values())),bookmarks=toc,pages=records)
    (folder/'qa.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if errors:
        raise ValueError('\n'.join(errors))
    return report
