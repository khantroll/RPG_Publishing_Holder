import json, sys
from pathlib import Path
from cartography import render, THEMES, digest


def fixture():
    def rect(x,y,w,h):return {'kind':'polygon','points':[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]}
    def f(kind,x,y,angle=0):return {'kind':kind,'at':[x,y],'angle':angle}
    return {'schema_version':1,'id':'theme-demo','title':'The Hall of Echoes','status':'draft','source':'Original synthetic test geometry, no external reference geometry copied','width':24,'height':18,'grid':1,
    'regions':[rect(1,1,6,4),rect(7,2,5,1),rect(12,1,5,6),rect(17,3,2,1),rect(19,2,4,4),rect(3,5,1,2),{'kind':'circle','center':[3.5,10.5],'radius':3.5},rect(3,14,1,3),rect(1,16,6,2),{'kind':'polygon','points':[[14,7],[15,7],[20,12],[20,13],[19,13],[14,8]]},rect(17,12,6,5),rect(4,15,13,1)],
    'walls':[[[7,2],[7,3]],[[12,2],[12,3]],[[17,3],[17,4]],[[3,5],[4,5]],[[3,14],[4,14]],[[14,7],[15,7]],[[17,15],[17,16]]],
    'features':[f('door',7,2.5,90),f('locked-door',12,2.5,90),f('secret-door',17,3.5,90),f('double-door',3.5,5),f('door',3.5,14),f('door',14.5,7),f('door',17,15.5,90),f('statue',3,2.5),f('stairs',15.5,5),f('pit',21,4),f('portal',3.5,10.5),f('pillar',2,9),f('pillar',5,9),f('pillar',2,12),f('pillar',5,12),f('pool',20.5,13.5),f('chest',21.5,16),f('altar',5.5,17)],
    'labels':[{'text':str(n),'at':p} for n,p in enumerate([[5.5,3.5],[14,3.8],[21,5.2],[3.5,13],[19,15],[2,17]],1)]}


if __name__=='__main__':
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=True)
    m=fixture(); (target/'synthetic.json').write_text(json.dumps(m,indent=2)+'\n')
    for t in THEMES:(target/f'synthetic-{t}.svg').write_text(render(m,t))
    print('Synthetic geometry SHA-256:',digest(m))
