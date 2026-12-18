import json, sys
from pathlib import Path
from cartography import render, THEMES, digest


def fixture():
    def rect(x,y,w,h):return {'kind':'polygon','points':[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]}
    def f(kind,x,y,angle=0):return {'kind':kind,'at':[x,y],'angle':angle}
    return {'schema_version':1,'id':'theme-demo','title':'The Hall of Echoes','status':'draft','source':'Original synthetic test geometry, no external reference geometry copied','width':24,'height':18,'grid':1,'scale':{'units_per_grid':5,'unit':'feet'},'presentation':{'north_arrow':True,'north_evidence':'synthetic fixture','scale_bar':5},
    'regions':[rect(1,1,6,4),rect(7,2,5,1),rect(12,1,5,6),rect(17,3,2,1),rect(19,2,4,4),rect(3,5,1,2),{'kind':'circle','center':[3.5,10.5],'radius':3.5},rect(3,14,1,3),rect(1,16,6,2),{'kind':'polygon','points':[[14,7],[15,7],[20,12],[20,13],[19,13],[14,8]]},rect(17,12,6,5),rect(4,15,13,1)],
    'walls':[{'id':'w1','from':[7,2],'to':[7,3]},{'id':'w2','from':[12,2],'to':[12,3]},{'id':'w3','from':[17,3],'to':[17,4]},{'id':'w4','from':[3,5],'to':[4,5]},{'id':'w5','from':[3,14],'to':[4,14]},{'id':'w6','from':[14,7],'to':[15,7]},{'id':'w7','from':[17,15],'to':[17,16]}],
    'doors':[{'wall_id':'w1','at':[7,2.5],'offset':.5,'width':.5,'orientation':0,'type':'single','state':'closed'},{'wall_id':'w2','at':[12,2.5],'offset':.5,'width':.5,'orientation':0,'type':'single','state':'locked'},{'wall_id':'w3','at':[17,3.5],'offset':.5,'width':.5,'orientation':0,'type':'secret','state':'closed'},{'wall_id':'w4','at':[3.5,5],'offset':.5,'width':.5,'orientation':90,'type':'double','state':'open'},{'wall_id':'w5','at':[3.5,14],'offset':.5,'width':.5,'orientation':90,'type':'single','state':'closed'},{'wall_id':'w6','at':[14.5,7],'offset':.5,'width':.5,'orientation':90,'type':'single','state':'closed'},{'wall_id':'w7','at':[17,15.5],'offset':.5,'width':.5,'orientation':0,'type':'single','state':'closed'}],
    'features':[f('statue',3,2.5),f('stairs',15.5,5),f('pit',21,4),f('portal',3.5,10.5),f('pillar',2,9),f('pillar',5,9),f('pillar',2,12),f('pillar',5,12),f('pool',20.5,13.5),f('chest',21.5,16),f('altar',5.5,17)],
    'labels':[{'text':str(n),'at':p} for n,p in enumerate([[5.5,3.5],[14,3.8],[21,5.2],[3.5,13],[19,15],[2,17]],1)]}


if __name__=='__main__':
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=True)
    m=fixture(); (target/'synthetic.json').write_text(json.dumps(m,indent=2)+'\n')
    for t in THEMES:(target/f'synthetic-{t}.svg').write_text(render(m,t))
    print('Synthetic geometry SHA-256:',digest(m))
