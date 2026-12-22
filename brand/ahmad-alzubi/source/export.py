"""Writes production SVGs to ../svg and a job list for the PNG renderer."""
import os,json
from concepts import *
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');J=[]
C={'on-light':('#0F1115','#9A7430'),'on-dark':('#F3F1EC','#C7A76C'),'black':('#000000',)*2,'white':('#FFFFFF',)*2}
for f in('svg','png','concepts'): os.makedirs(f'{R}/{f}',exist_ok=True)
def w(p,s): open(f'{R}/{p}.svg','w').write(s)
I={'monogram-display':sym(6),'monogram-text':sym(6,'text'),'monogram-micro':sym(6,'micro'),'wordmark':prim(8),'wordmark-small':prim(9),'lockup-stacked':prim(6),'lockup-horizontal':prim(7)}
for n,it in I.items():
    for c,v in C.items():
        w(f'svg/{n}-{c}',svg(it,v,standalone=True,prec=2))
        if n in('monogram-display','lockup-stacked','lockup-horizontal','wordmark'): J.append(dict(out=f'png/{n}-{c}.png',w=2400,svg=svg(it,v,w=2400,prec=2)))
def tile(out,s,cut,bg,v,k):
    J.append(dict(out=out,w=s,h=s,svg=f'<div style="width:{s}px;height:{s}px;background:{bg};display:flex;align-items:center;justify-content:center">{svg(sym(6,cut),v,w=s*k,prec=2)}</div>'))
tile('png/instagram-profile-1080.png',1080,'display','#0F1115',C['on-dark'],.60)
tile('png/app-icon-180.png',180,'text','#0F1115',C['on-dark'],.72)
for s in(32,16): tile(f'png/favicon-{s}.png',s,'micro','transparent',C['on-light'],1)
J.append(dict(out='png/video-watermark-white.png',w=600,svg=svg(sym(6,'text'),C['white'],w=600,prec=2)))
for n,k in enumerate(('shared-stroke','missing-crossbar','one-mass-one-cut','one-initial-two-names','signing-line'),1):
    w(f'concepts/{n}-{k}',svg(prim(n),('#000000',)*3,standalone=True));w(f'concepts/{n}-{k}-symbol',svg(sym(n),('#000000',)*2,standalone=True))
json.dump(J,open('/tmp/logo_jobs.json' if not os.environ.get('JOBS') else os.environ['JOBS'],'w'))
