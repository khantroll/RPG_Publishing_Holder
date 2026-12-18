"""Build private Black Pyramid inn maps and three complete text editions."""
import argparse, json, textwrap, zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INN_GROUND = r'''--------------------------
|          ===         -b|
|  ======       =      --|
|          ===     ---   |
\               =  -a-   |
|  ======  ===     ---   |
|                        |
--------------------------'''
INN_FIRST = r'''--------------------------
| 1 | 2 | 3 | 4 | 5 | 6|b|
|-\---\---\---\---\---\--|
|                        |
|-\----\----\-----\----\-|
| 7  | 8  | 9  | 10 | 11 |
|    |    |    |    |    |
--------------------------'''
INN_ROOM10 = r'''----\----
|=     =|
|=  +  =|
|       |
|=x= = =|
|= = = =|
----w----'''
INN_ROOM3 = r'''---/--
|=  =|
|=  =|'''

EDITION = {
    'classic': ('Classic TSR-inspired edition', '#2f7897', '#ffffff', 'classic-blue'),
    'monochrome': ('Old-school monochrome edition', '#202020', '#ffffff', 'monochrome'),
    'parchment': ('Modern parchment fantasy edition', '#694c2f', '#f2e2bf', 'parchment'),
}


def font(size, mono=False):
    candidates = ['C:/Windows/Fonts/consola.ttf', 'C:/Windows/Fonts/DejaVuSansMono.ttf'] if mono else ['C:/Windows/Fonts/georgia.ttf', 'C:/Windows/Fonts/arial.ttf']
    for candidate in candidates:
        if Path(candidate).exists(): return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def grid_map(text, name):
    rows=text.splitlines(); width=max(map(len,rows)); height=len(rows)
    labels=[]
    for y,row in enumerate(rows):
        for token in __import__('re').finditer(r'\b(?:10|11|[1-9])\b',row):
            labels.append({'text':token.group(), 'at':[token.start()+.5,y+.5], 'provenance':{'confidence':'confirmed','source_span':f'{name} ASCII row {y+1}'}})
    return {'schema_version':1,'id':name,'title':f'Iron Stomach Inn — {name.replace("inn-","").replace("-"," ").title()}',
            'status':'draft','source':'Verified Black Pyramid manuscript, inn map section','width':width,'height':height,'grid':1,
            'regions':[{'id':'source-grid-floor','kind':'polygon','points':[[1,1],[width-1,1],[width-1,height-1],[1,height-1]],
                       'provenance':{'confidence':'inferred','source_span':f'{name} ASCII map','note':'Bounding floor placeholder; architectural walls remain source-grid evidence.'}}],
            'walls':[],'doors':[],'features':[],'labels':labels,'source_grid':rows,
            'notes':['Referee-only source reconstruction; room interiors and wall intervals require tracing review.']}


def render_edition(source, maps, output, edition):
    title, ink, paper, map_theme = EDITION[edition]
    W,H=1275,1650; margin=90; body=font(18,True); heading=font(34); small=font(14)
    lines=source.splitlines(); pages=[]
    intro=[title,'The Black Pyramid of the Ancient Cloakers','Author: R.J.H.A. (Richard) Broekman',
           'Original source text reproduced verbatim in the following pages.',
           'Editorial note: reconstructed map geometry is marked inferred and remains referee-only.']
    def page(header):
        img=Image.new('RGB',(W,H),paper); d=ImageDraw.Draw(img); d.rectangle((0,0,W,92),fill=ink); d.text((margin,25),header,font=heading,fill=paper); return img,d
    img,d=page(title)
    y=145
    for line in intro: d.text((margin,y),line,font=font(22 if y==145 else 18),fill=ink); y+=42
    pages.append(img)
    per=71
    for index in range(0,len(lines),per):
        img,d=page('The Black Pyramid — original text'); y=125
        for line in lines[index:index+per]:
            d.text((margin,y),line[:118],font=body,fill=ink); y+=20
        d.text((margin,H-45),f'Original text lines {index+1}–{min(len(lines),index+per)}',font=small,fill=ink); pages.append(img)
    for map_id,png in maps:
        if not png.exists(): continue
        img,d=page(f'{title} — {map_id}')
        source_img=Image.open(png).convert('RGB'); source_img.thumbnail((W-2*margin,H-180)); img.paste(source_img,((W-source_img.width)//2,125)); pages.append(img)
    output.parent.mkdir(parents=True,exist_ok=True); pages[0].save(output,save_all=True,append_images=pages[1:],resolution=150)


def build(zip_path, collection_dir, output):
    with zipfile.ZipFile(zip_path) as z: source=z.read('black_pyramid.txt').decode('utf-8',errors='replace')
    inns=collection_dir/'inns'; inns.mkdir(parents=True,exist_ok=True)
    for name,text in [('inn-ground',INN_GROUND),('inn-first',INN_FIRST),('inn-room-10',INN_ROOM10),('inn-room-3',INN_ROOM3)]:
        (inns/f'{name}-source.txt').write_text(text+'\n',encoding='utf-8'); (inns/f'{name}.json').write_text(json.dumps(grid_map(text,name),indent=2)+'\n',encoding='utf-8')
    for edition in EDITION:
        maps=[(f'Pyramid Floor {floor}',collection_dir/'maps'/f'source-grid-floor-{floor}-{EDITION[edition][3]}.png') for floor in range(1,5)]
        render_edition(source,maps,output/'editions'/f'black-pyramid-{edition}.pdf',edition)
    (output/'source-text-copy.txt').write_text(source,encoding='utf-8')


def main():
    p=argparse.ArgumentParser(); p.add_argument('zip_path',type=Path); p.add_argument('collection',type=Path); p.add_argument('output',type=Path); a=p.parse_args(); build(a.zip_path,a.collection,a.output)


if __name__=='__main__': main()
