"""Build private searchable Black Pyramid editions from editable HTML/CSS."""
import argparse, hashlib, html, json, re, tempfile, time, zipfile
from pathlib import Path
import pymupdf as fitz
import subprocess
from PIL import Image, ImageChops, ImageStat

EDITIONS = {'classic': ('Classic TSR-inspired edition','#174d85','#fff','classic-blue'), 'monochrome': ('Old-school monochrome edition','#222','#fff','monochrome'), 'parchment': ('Modern parchment fantasy edition','#694c2f','#f2e2bf','parchment')}
INNS = {
    'inn-ground': ['--------------------------','|          ===         -b|','|  ======       =      --|','|          ===     ---   |','\\               =  -a-   |','|  ======  ===     ---   |','|                        |','--------------------------'],
    'inn-first': ['--------------------------','| 1 | 2 | 3 | 4 | 5 | 6|b|','|-\\---\\---\\---\\---\\---\\--|','|                        |','|-\\----\\----\\-----\\----\\-|','| 7  | 8  | 9  | 10 | 11 |','|    |    |    |    |    |','--------------------------'],
    'inn-room-10': ['----\\----','|=     =|','|=  +  =|','|       |','|=x= = =|','|= = = =|','----w----'],
    'inn-room-3': ['---/--','|=  =|','|=  =|','| == |','------']}

def normalize(text): return re.sub(r'\s+', ' ', text.replace('\\n', ' ').replace('\x00', '').replace('\x1a', '')).strip()
def extracted_source(text):
    marker='The following content is the complete original manuscript'
    start=text.find(marker)
    if start >= 0:
        content_start=text.find('The Black Pyramid of the Ancient Cloakers', start+len(marker))
        text=text[content_start if content_start >= 0 else start+len(marker):]
    else: text = text[text.find('Original adventure text') + len('Original adventure text'):]
    text = re.sub(r'Page\s+\d+', ' ', text)
    end=text.rfind('Canonical cartography')
    if end >= 0: text=text[:end]
    return text
def source_tokens(text):
    text=re.sub(r'Page\s+\d+', ' ', text.replace('\\n',' ')).replace('\x00','').replace('\x1a','')
    return re.findall(r'[A-Za-z0-9]+|[^\w\s]', text)
def fidelity_result(source, extracted):
    wanted=source_tokens(source); available=source_tokens(extracted_source(extracted)); span=min(24, len(wanted))
    starts=[]
    for i in range(0, len(available)-span+1):
        if available[i:i+span] == wanted[:span]: starts.append(i)
    exact=[i for i in starts if available[i:i+len(wanted)] == wanted]
    return {'source_fidelity_pass':bool(wanted) and available==wanted, 'source_token_count':len(wanted), 'source_sequence_occurrences':len(exact), 'source_missing_or_reordered':not wanted or available!=wanted}
def grid_map(text, name):
    rows=text.splitlines(); labels=[]; walls=[]; doors=[]; features=[]
    for y,row in enumerate(rows):
        for token in re.finditer(r'\b(?:10|11|[1-9])\b',row): labels.append({'text':token.group(),'at':[token.start()+.5,y+.5],'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}'}})
        for x,char in enumerate(row):
            if char == '-': walls.append({'id':f'wall-{len(walls)+1}','from':[x,y+.5],'to':[x+1,y+.5],'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}, column {x+1}'}})
            elif char == '|': walls.append({'id':f'wall-{len(walls)+1}','from':[x+.5,y],'to':[x+.5,y+1],'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}, column {x+1}'}})
            elif char in r'\\/': doors.append({'at':[x+.5,y+.5],'orientation':90 if char == '\\' else 0,'type':'single','state':'closed','provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}, column {x+1}'}})
            elif char not in ' =': features.append({'kind':'marker','label':char,'at':[x+.5,y+.5],'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}, column {x+1}'}})
    return {'schema_version':1,'id':name,'title':f'Iron Stomach Inn — {name}','status':'draft','source':'Verified Black Pyramid manuscript, inn map section','width':max(map(len,rows)),'height':len(rows),'grid':1,'regions':[],'walls':walls,'doors':doors,'features':features,'labels':labels,'source_grid':rows,'notes':['Explicit wall, door and feature glyph traces are preserved. Closed floor polygons and navigation are not inferred from ASCII spacing.']}
def css(ink,paper): return f'''@page {{ size: Letter; margin:.62in .7in .7in; @bottom-right {{ content:"Page " counter(page); font-size:8pt; color:{ink} }} }} body {{ color:#211b16; background:{paper}; font-family:"DejaVu Serif",serif; font-size:10.5pt; line-height:1.38; font-variant-ligatures:none; font-feature-settings:"liga" 0 }} h1 {{ color:{ink}; font-size:25pt; page-break-before:always }} h1.title {{ page-break-before:avoid; margin-top:2.2in; font-size:31pt }} h2 {{ color:{ink}; border-bottom:1.2pt solid {ink}; padding-bottom:.08in; page-break-after:avoid }} h3 {{ color:{ink}; font-size:14pt; page-break-after:avoid }} p {{ orphans:3; widows:3 }} .contents {{ page-break-after:always }} .contents a {{ color:{ink}; text-decoration:none }} .notice {{ border:1pt solid {ink}; padding:.12in .16in; margin:.2in 0; font-size:9pt }} .encounter {{ margin:.18in 0 .3in; page-break-inside:auto }} .encounter h2 {{ margin-bottom:.08in }} .read-aloud {{ border-left:3pt solid {ink}; padding:.08in .14in; margin:.12in .08in; font-style:italic }} .stat-block {{ border:1pt solid {ink}; padding:.1in .14in; margin:.15in 0; page-break-inside:avoid }} .stat-block table {{ width:100%; border-collapse:collapse; font-size:9pt }} .stat-block td {{ padding:.025in .05in; vertical-align:top }} .stat-block td:first-child {{ font-weight:bold; width:31% }} .source-table {{ font-family:"DejaVu Sans Mono",monospace; font-size:8pt; white-space:pre-wrap; background:rgba(255,255,255,.35); padding:.1in }} .handout {{ border:1pt solid {ink}; padding:.2in; font-family:"DejaVu Serif",serif; font-size:11pt; page-break-inside:avoid }} .map-page {{ page-break-before:always; text-align:center }} .map-page img {{ width:100%; max-height:8.2in; object-fit:contain }} .appendix {{ page-break-before:always }}'''

def blocks(source):
    """Split source without rewriting its words; layout wrappers are editorial."""
    result=[]; current=[]
    heading=re.compile(r'^\s*(?:(\d{1,2})\)\s+(.+)|(\d+\.\d+)\s+(.+)|(Appendix\s+\d+:.*)|(Floor\s+[1-4])\s*)$')
    for line in source.splitlines():
        match=heading.match(line)
        if match:
            if current: result.append(('paragraph', current)); current=[]
            result.append(('heading', [line])); continue
        if not line.strip():
            if current: result.append(('paragraph', current)); current=[]
        else: current.append(line)
    if current: result.append(('paragraph', current))
    return result

def structured_source(source):
    out=['<section id="original-manuscript"><h1>Original adventure text</h1><p class="notice">The following content is the complete original manuscript, preserved word-for-word and arranged into readable paragraphs and keyed sections for this proof. The wrappers, contents and formatting are editorial additions.</p>']
    encounter=None; stat_rows=[]
    for kind, lines in blocks(source):
        if kind == 'heading':
            text=' '.join(lines); match=re.match(r'\s*(\d{1,2})\)', text)
            if match:
                if encounter: out.append('</article>')
                encounter=match.group(1); out.append(f'<article class="encounter" id="pyramid-{encounter}"><h2>{html.escape(text)}</h2>')
            else:
                if encounter: out.append('</article>'); encounter=None
                out.append(f'<h2>{html.escape(text)}</h2>')
            continue
        text=' '.join(lines)
        if any(line.startswith(('Name:', 'Armor Type:', 'Armor Class:', 'Movement:', 'Hit Dice:', 'THAC0:')) for line in lines):
            rows=[]
            for line in lines:
                if ':' in line and not line.startswith(('http:', 'https:')):
                    key,value=line.split(':',1); rows.append(f'<tr><td>{html.escape(key.strip())}:</td><td>{html.escape(value.strip())}</td></tr>')
                else: rows.append(f'<tr><td colspan="2">{html.escape(line)}</td></tr>')
            out.append('<div class="stat-block"><table>' + ''.join(rows) + '</table></div>')
        elif re.search(r'"[^"\n]{20,}"', text):
            out.append(f'<blockquote class="read-aloud">{html.escape(text)}</blockquote>')
        elif any(line.startswith(('Legend:', 'Legenda:', '----', '----')) for line in lines):
            out.append(f'<div class="source-table">{html.escape("\n".join(lines))}</div>')
        else: out.append(f'<p>{html.escape(text)}</p>')
    if encounter: out.append('</article>')
    return ''.join(out) + '</section>'

def handouts(source):
    quotes=re.findall(r'The note bares the following text:\s*"(.*?)"\s*When someone reads', source, flags=re.S)
    if not quotes: return '<section id="handouts"><h1>Player handouts</h1><p>No separately approved player-facing handout text was identified in the verified manuscript.</p></section>'
    items=''.join(f'<article class="handout"><h2>Source handout {i}</h2><p>{html.escape(q)}</p><p><em>Editorial handout extraction; referee triggers remain in the manuscript.</em></p></article>' for i,q in enumerate(quotes,1))
    return '<section id="handouts"><h1>Player handouts</h1><p>These handout candidates contain only explicitly quoted source passages. They are not player-safe until a referee approves visibility.</p>'+items+'</section>'
def document(source,collection,edition):
    title,ink,paper,theme=EDITIONS[edition]; sections=[f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css(ink,paper)}</style></head><body>','<h1 class="title">The Black Pyramid of the Ancient Cloakers</h1>',f'<p><strong>{html.escape(title)}</strong></p><p>Author: R.J.H.A. (Richard) Broekman</p>','<div class="notice"><strong>Editorial boundary.</strong> The manuscript is preserved in full. Typography, contents, encounter cards, stat tables, handout candidates and cartography pages are editorial layout additions.</div>','<section class="contents"><h1>Contents</h1><ul><li><a href="#original-manuscript">Original adventure text</a></li><li><a href="#maps">Canonical cartography</a></li><li><a href="#handouts">Player handout candidates</a></li><li><a href="#inns">Inn map appendices</a></li></ul></section>',structured_source(source),'<section id="maps"><h1>Canonical cartography</h1><p>These maps use the traced v0.4.1 geometry engine. Source-grid traces follow as reference appendices.</p>']
    for floor in range(1,5):
        for label,path,appendix in [(f'Pyramid Floor {floor}',collection/'maps'/f'floor-{floor}-{theme}.svg',False),(f'Pyramid Floor {floor} — source-grid appendix',collection/'maps'/f'source-grid-floor-{floor}-{theme}.svg',True)]:
            if path.exists(): sections.append(f'<section class="{"appendix" if appendix else "map-page"}"><h2>{html.escape(label)}</h2><img src="{path.as_uri()}" alt="{html.escape(label)}"></section>')
    sections.append('</section><section id="inns"><h1>Inn map source appendices</h1>')
    for name,rows in INNS.items():
        text='\n'.join(rows); (collection/'inns').mkdir(parents=True,exist_ok=True); (collection/'inns'/f'{name}-source.txt').write_text(text+'\n',encoding='utf-8'); (collection/'inns'/f'{name}.json').write_text(json.dumps(grid_map(text,name),indent=2)+'\n',encoding='utf-8'); sections.append(f'<h2>{html.escape(name.replace("-"," ").title())}</h2><pre class="original-source">{html.escape(text)}</pre>')
    sections.append('</section>'+handouts(source))
    return ''.join(sections)+'</body></html>'
def chrome_pdf(html_path, pdf, timeout=120):
    """Print to PDF, then stop Chrome: headless Chrome can linger after writing."""
    chrome = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    if not chrome.exists():
        raise RuntimeError('No supported HTML-to-PDF backend is available')
    pdf = Path(pdf).resolve(); pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix='rpg-publishing-chrome-', ignore_cleanup_errors=True) as profile:
        process = subprocess.Popen([str(chrome), '--headless=new', '--disable-gpu', '--disable-extensions', '--no-pdf-header-footer', '--no-first-run', f'--user-data-dir={profile}', f'--print-to-pdf={pdf}', Path(html_path).resolve().as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + timeout
        try:
            while True:
                try:
                    with pdf.open('rb') as stream:
                        stream.seek(max(0, pdf.stat().st_size - 1024))
                        if stream.read().rstrip().endswith(b'%%EOF'):
                            break
                except (FileNotFoundError, PermissionError):
                    pass  # Windows may lock the file until Chrome finishes writing.
                if process.poll() is not None and not pdf.exists(): raise RuntimeError('Chrome exited without writing a PDF')
                if time.monotonic() > deadline: raise TimeoutError(f'Chrome did not finish {pdf.name}')
                time.sleep(.1)
        finally:
            process.kill()
            try: process.wait(timeout=5)
            except subprocess.TimeoutExpired: pass  # Windows can reap Chrome slowly; the PDF is already complete
def render_pdf(source_html, html_path, pdf):
    try:
        from weasyprint import HTML
        HTML(string=source_html, base_url=str(html_path.parent)).write_pdf(str(pdf))
        return 'weasyprint'
    except (ImportError, OSError):
        chrome_pdf(html_path, pdf)
        return 'chrome-headless'

BOOKMARKS = ('Original adventure text', 'Canonical cartography', 'Inn map source appendices', 'Player handouts')
def heading_page(doc, title, size=18):
    """Return the only page that sets title as a display heading (contents entries are smaller)."""
    pages = [i for i, page in enumerate(doc, 1) for block in page.get_text('dict')['blocks'] for line in block.get('lines', [])
             if ''.join(span['text'] for span in line['spans']).strip() == title and line['spans'][0]['size'] >= size]
    if len(pages) != 1: raise RuntimeError(f'Expected one heading for bookmark {title!r}, found pages {pages}')
    return pages[0]
def bookmark_errors(doc, expected=BOOKMARKS):
    if tuple(title for _, title, _ in doc.get_toc()) != tuple(expected):
        return ['Missing, extra or reordered bookmarks']
    return [f'{title}: points to {page}, heading is on {heading_page(doc, title)}' for _, title, page in doc.get_toc() if page != heading_page(doc, title)]
def add_toc(pdf):
    doc=fitz.open(pdf); doc.set_toc([[1, title, heading_page(doc, title)] for title in BOOKMARKS]); temp=Path(str(pdf)+'.tmp'); doc.save(temp); doc.close(); temp.replace(pdf)
def tile_error(actual, expected, tiles=16):
    """Worst mean channel difference of any tile, so one blank room cannot be averaged away."""
    size = (tiles*24, tiles*24)  # equal tiles; smoothing absorbs antialiasing and font hinting
    delta = ImageChops.difference(*(im.convert('RGB').resize(size, Image.Resampling.BOX) for im in (actual, expected)))
    return max(max(ImageStat.Stat(delta.crop((x, y, x+24, y+24))).mean) for x in range(0, size[0], 24) for y in range(0, size[1], 24))
def map_pixel_check(doc, references, limit=36):
    """Compare each printed map with its independent CairoSVG rendering."""
    checks=[]
    for title, reference in references.items():
        expected=Image.open(reference); aspect=expected.width/expected.height
        pages=[p for p in doc if title in (line.strip() for line in p.get_text().splitlines())]
        if len(pages)!=1: checks.append({'map':title,'pass':False,'reason':f'{len(pages)} map pages'}); continue
        frames=[r for r in (d['rect'] for d in pages[0].get_drawings()) if r.height and r.width>pages[0].rect.width*.5 and abs(r.width/r.height-aspect)<aspect*.02]
        if not frames: checks.append({'map':title,'pass':False,'reason':'map frame not found'}); continue
        pix=pages[0].get_pixmap(clip=max(frames,key=lambda r:r.width),matrix=fitz.Matrix(2,2),alpha=False)
        error=tile_error(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),expected)
        checks.append({'map':title,'page':pages[0].number+1,'worst_tile_error':round(error,1),'pass':error<limit})
    return checks
def build(zip_path,collection,output):
    with zipfile.ZipFile(zip_path) as archive: source=archive.read('black_pyramid.txt').decode('utf-8')
    (output/'publishing-source').mkdir(parents=True,exist_ok=True); (output/'source-text-copy.txt').write_text(source,encoding='utf-8'); validation={'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'editions':{}}
    for edition in EDITIONS:
        source_html=document(source,collection,edition); html_path=output/'publishing-source'/f'black-pyramid-{edition}.html'; html_path.write_text(source_html,encoding='utf-8'); pdf=output/'editions'/f'black-pyramid-{edition}.pdf'; pdf.parent.mkdir(parents=True,exist_ok=True); backend=render_pdf(source_html,html_path,pdf); add_toc(pdf); doc=fitz.open(pdf); extracted='\n'.join(p.get_text() for p in doc); fidelity=fidelity_result(source,extracted); pixels=map_pixel_check(doc,{f'Pyramid Floor {n}':collection/'maps'/f'floor-{n}-{EDITIONS[edition][3]}.png' for n in range(1,5)}); bookmarks=bookmark_errors(doc); validation['editions'][edition]={'pdf_pages':len(doc),'pdf_bytes':pdf.stat().st_size,**fidelity,'map_pixel_checks':pixels,'bookmark_errors':bookmarks,'toc_entries':len(doc.get_toc()),'embedded_font_names':sorted({font[3] for p in doc for font in p.get_fonts()}),'backend':backend};
        representative=output/'page-previews'/edition; representative.mkdir(parents=True,exist_ok=True)
        for page_no in sorted({0, min(1,len(doc)-1), min(8,len(doc)-1), len(doc)-1}):
            pix=doc[page_no].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False); pix.save(str(representative/f'page-{page_no+1:03d}.png'))
        doc.close()
        if not fidelity['source_fidelity_pass']: raise RuntimeError(f'Source fidelity failed for {edition}: missing, duplicated or reordered manuscript tokens')
        if bookmarks: raise RuntimeError(f'Bookmark destinations are wrong for {edition}: {bookmarks}')
        if not all(check['pass'] for check in pixels): raise RuntimeError(f'PDF map pixel check failed for {edition}: {pixels}')
    (output/'pdf-validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
def main():
    p=argparse.ArgumentParser(); p.add_argument('zip_path',type=Path); p.add_argument('collection',type=Path); p.add_argument('output',type=Path); a=p.parse_args(); build(a.zip_path,a.collection,a.output)
if __name__=='__main__': main()
