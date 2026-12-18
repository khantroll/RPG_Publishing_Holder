"""Build private searchable Black Pyramid editions from editable HTML/CSS."""
import argparse, hashlib, html, json, re, tempfile, zipfile
from pathlib import Path
import fitz
import subprocess

EDITIONS = {'classic': ('Classic TSR-inspired edition','#174d85','#fff','classic-blue'), 'monochrome': ('Old-school monochrome edition','#222','#fff','monochrome'), 'parchment': ('Modern parchment fantasy edition','#694c2f','#f2e2bf','parchment')}
INNS = {
    'inn-ground': ['--------------------------','|          ===         -b|','|  ======       =      --|','|          ===     ---   |','\\               =  -a-   |','|  ======  ===     ---   |','|                        |','--------------------------'],
    'inn-first': ['--------------------------','| 1 | 2 | 3 | 4 | 5 | 6|b|','|-\\---\\---\\---\\---\\---\\--|','|                        |','|-\\----\\----\\-----\\----\\-|','| 7  | 8  | 9  | 10 | 11 |','|    |    |    |    |    |','--------------------------'],
    'inn-room-10': ['----\\----','|=     =|','|=  +  =|','|       |','|=x= = =|','|= = = =|','----w----'],
    'inn-room-3': ['---/--','|=  =|','|=  =|']}

def normalize(text): return re.sub(r'\s+', ' ', text.replace('\\n', ' ').replace('\x00', '').replace('\x1a', '')).strip()
def extracted_source(text):
    text = text[text.find('Original adventure text') + len('Original adventure text'):]
    text = re.sub(r'Page\s+\d+', ' ', text)
    text = re.sub(r'Canonical cartography.*', '', text, flags=re.S)
    return text
def grid_map(text, name):
    rows=text.splitlines(); labels=[]
    for y,row in enumerate(rows):
        for token in re.finditer(r'\b(?:10|11|[1-9])\b',row): labels.append({'text':token.group(),'at':[token.start()+.5,y+.5],'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}'}})
    return {'schema_version':1,'id':name,'title':f'Iron Stomach Inn — {name}','status':'draft','source':'Verified Black Pyramid manuscript, inn map section','width':max(map(len,rows)),'height':len(rows),'grid':1,'regions':[],'walls':[],'doors':[],'features':[],'labels':labels,'source_grid':rows,'notes':['Source-grid appendix; architectural reconstruction remains unresolved.']}
def css(ink,paper): return f'''@page {{ size: Letter; margin:.65in .7in .7in; @bottom-right {{ content:"Page " counter(page); font-size:8pt; color:{ink} }} }} body {{ color:#211b16; background:{paper}; font-family:"DejaVu Serif",serif; font-size:10.5pt; line-height:1.35 }} h1 {{ color:{ink}; font-size:25pt; page-break-before:always }} h1.title {{ page-break-before:avoid; margin-top:2.4in; font-size:31pt }} h2 {{ color:{ink}; border-bottom:1.2pt solid {ink}; padding-bottom:.08in; page-break-after:avoid }} .notice {{ border:1pt solid {ink}; padding:.12in .16in; margin:.2in 0; font-size:9pt }} .original-source {{ white-space:pre-wrap; font-family:"DejaVu Sans Mono",monospace; font-size:7.5pt; line-height:1.18; padding:.12in }} .map-page {{ page-break-before:always; text-align:center }} .map-page img {{ width:100%; max-height:8.2in; object-fit:contain }} .appendix {{ page-break-before:always }}'''
def document(source,collection,edition):
    title,ink,paper,theme=EDITIONS[edition]; sections=[f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css(ink,paper)}</style></head><body>','<h1 class="title">The Black Pyramid of the Ancient Cloakers</h1>',f'<p><strong>{html.escape(title)}</strong></p><p>Author: R.J.H.A. (Richard) Broekman</p>','<div class="notice"><strong>Editorial boundary.</strong> The original manuscript below is reproduced verbatim. Reconstructed cartography is an editorial referee aid, marked by source confidence.</div>',f'<h1 id="original">Original adventure text</h1><pre class="original-source">{html.escape(source)}</pre>','<h1 id="maps">Canonical cartography</h1><p>These maps use the traced v0.4.1 geometry engine. Source-grid traces follow as reference appendices.</p>']
    for floor in range(1,5):
        for label,path,appendix in [(f'Pyramid Floor {floor}',collection/'maps'/f'floor-{floor}-{theme}.svg',False),(f'Pyramid Floor {floor} — source-grid appendix',collection/'maps'/f'source-grid-floor-{floor}-{theme}.svg',True)]:
            if path.exists(): sections.append(f'<section class="{"appendix" if appendix else "map-page"}"><h2>{html.escape(label)}</h2><img src="{path.as_uri()}" alt="{html.escape(label)}"></section>')
    sections.append('<h1 id="inns">Inn map source appendices</h1>')
    for name,rows in INNS.items():
        text='\n'.join(rows); (collection/'inns').mkdir(parents=True,exist_ok=True); (collection/'inns'/f'{name}-source.txt').write_text(text+'\n',encoding='utf-8'); (collection/'inns'/f'{name}.json').write_text(json.dumps(grid_map(text,name),indent=2)+'\n',encoding='utf-8'); sections.append(f'<h2>{html.escape(name.replace("-"," ").title())}</h2><pre class="original-source">{html.escape(text)}</pre>')
    return ''.join(sections)+'</body></html>'
def render_pdf(source_html, html_path, pdf):
    try:
        from weasyprint import HTML
        HTML(string=source_html, base_url=str(html_path.parent)).write_pdf(str(pdf))
        return 'weasyprint'
    except (ImportError, OSError):
        chrome = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
        if not chrome.exists():
            raise RuntimeError('No supported HTML-to-PDF backend is available')
        profile = tempfile.mkdtemp(prefix='rpg-publishing-chrome-')
        try:
            subprocess.run([str(chrome), '--headless=new', '--disable-gpu', '--no-sandbox', '--disable-extensions', '--no-pdf-header-footer', '--no-first-run', f'--user-data-dir={profile}', f'--print-to-pdf={pdf}', html_path.as_uri()], check=True, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            if not pdf.exists() or pdf.stat().st_size == 0:
                raise
        return 'chrome-headless'

def add_toc(pdf):
    doc=fitz.open(pdf); page=next((i+1 for i,p in enumerate(doc) if 'Canonical cartography' in p.get_text()),min(2,len(doc))); doc.set_toc([[1,'Original adventure text',1],[1,'Canonical cartography',page],[1,'Inn map source appendices',len(doc)]]); temp=Path(str(pdf)+'.tmp'); doc.save(temp); doc.close(); temp.replace(pdf)
def build(zip_path,collection,output):
    with zipfile.ZipFile(zip_path) as archive: source=archive.read('black_pyramid.txt').decode('utf-8')
    (output/'publishing-source').mkdir(parents=True,exist_ok=True); (output/'source-text-copy.txt').write_text(source,encoding='utf-8'); validation={'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'editions':{}}
    for edition in EDITIONS:
        source_html=document(source,collection,edition); html_path=output/'publishing-source'/f'black-pyramid-{edition}.html'; html_path.write_text(source_html,encoding='utf-8'); pdf=output/'editions'/f'black-pyramid-{edition}.pdf'; pdf.parent.mkdir(parents=True,exist_ok=True); backend=render_pdf(source_html,html_path,pdf); add_toc(pdf); doc=fitz.open(pdf); extracted='\n'.join(p.get_text() for p in doc); validation['editions'][edition]={'pdf_pages':len(doc),'pdf_bytes':pdf.stat().st_size,'source_text_match_normalized':normalize(source) in normalize(extracted_source(extracted)),'toc_entries':len(doc.get_toc()),'embedded_font_names':sorted({font[3] for p in doc for font in p.get_fonts()}),'backend':backend}; doc.close()
    (output/'pdf-validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
def main():
    p=argparse.ArgumentParser(); p.add_argument('zip_path',type=Path); p.add_argument('collection',type=Path); p.add_argument('output',type=Path); a=p.parse_args(); build(a.zip_path,a.collection,a.output)
if __name__=='__main__': main()
