"""Check a finished edition against private evidence, independently of the build report."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageChops

import complete as book
from book import pdf, check_page, compact


def references(ms, leaves):
    """Resolve numbered mentions in both scopes, including lists and wrapped lines."""
    result = []
    text = '\n'.join(ms.lines)
    # The inn uses both parenthesized numbers and a spelled-out room in the letter.
    text = re.sub(r'\broom \((\d+)\)',r'room \1',text,flags=re.I)
    text = re.sub(r'\broom ten\b','room 10',text,flags=re.I)
    pattern = r'\b(rooms?|door|cage|place|floor|appendix)\s+(\d+(?:(?:,\s*|\s+(?:or|and|to)\s+)\d+)*)'
    for m in re.finditer(pattern, text, re.I):
        line = text.count('\n',0,m.start())+1
        kind = m[1].lower()
        for token in re.findall(r'\d+',m[2]):
            key = int(token)
            if kind in ('floor','appendix'):
                scope = kind
                dest = ([499,648,880,1237] if kind=='floor' else [1290,1398,1442,1558])[key-1] if 1<=key<=4 else None
            elif line<435:
                scope = 'inn'
                dest = {3:426,10:415}.get(key,393) if 1<=key<=11 else None
            else:
                scope = 'pyramid'
                dest = (book.ROOMS[key-1] or 840) if 1<=key<=40 else None
            if not dest:
                raise ValueError(f'Unresolved {scope} {key} at line {line}')
            result.append(dict(line=line,scope=scope,key=key,target_line=dest,page=book.locate(leaves,dest)))
    return result


def audit(src, directory, edition, theme):
    ms = book.ds.Manuscript(src.read_bytes())
    leaves = book.build_pages(ms,directory,theme)
    refs = references(ms,leaves)
    final = edition/f'Black-Pyramid-{theme}.pdf'
    digest = hashlib.sha256(final.read_bytes()).hexdigest()
    report = json.loads((edition/'verification.json').read_text(encoding='utf8'))
    if not report['passed'] or digest != report['pdf_sha256']:
        raise ValueError('unaccepted or changed PDF')
    errors = []
    with pdf.open(final) as doc:
        if doc.get_toc()!=book.navigation(ms,leaves,directory) or len(doc)!=len(leaves):
            raise ValueError('incomplete navigation')
        if doc.embfile_get(0)!=src.read_bytes():
            raise ValueError('manuscript attachment changed')
        spans = [p.span for p in leaves if p.span]
        if [i for a,b in spans for i in range(a,b+1)] != list(range(1,len(ms.lines)+1)):
            raise ValueError('non-contiguous source inventory')
        for p,leaf in zip(doc,leaves):
            check_page(p,leaf)
            for frame in leaf.frames:
                book.map_check(p,frame,errors)
            if theme=='monochrome':
                pix = p.get_pixmap(matrix=pdf.Matrix(1.5,1.5))
                r,g,b = Image.frombytes('RGB',(pix.width,pix.height),pix.samples).split()
                if any(ImageChops.difference(r,channel).getbbox() for channel in (g,b)):
                    errors.append(f'colour on {p.number+1}')
        for i,leaf in enumerate(leaves[-4:],1):
            pix = doc[len(doc)-5+i].get_pixmap(dpi=300)
            with Image.open(edition/f'player-{i}.png') as im:
                if im.info.keys()-{'dpi'} or im.tobytes()!=pix.samples:
                    errors.append(f'prop {i}: metadata or pixels')
        for level,label,n in doc.get_toc():
            if level==2 and compact(label) not in compact(doc[n-1].get_text()):
                errors.append(label)
        if errors:
            raise ValueError(errors)
    evidence = dict(pdf_sha256=digest, source_lines=len(ms.lines), scoped_references=refs,
                    reference_numbers=book.ds.check_facts(ms), player_images=4,
                    map_cells=sum(m['cells'] for m in report['maps']), bookmarks=len(report['bookmarks']))
    (edition/'audit.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    print(theme,digest,len(refs),evidence['map_cells'],evidence['reference_numbers'])


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('maps',type=Path)
    parser.add_argument('edition',type=Path)
    parser.add_argument('theme',choices=book.maps.PALETTE)
    args = parser.parse_args()
    audit(args.source,args.maps,args.edition,args.theme)
