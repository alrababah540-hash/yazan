"""SVG and PNG exports for every round 2 concept."""
import sys,os,json,runpy
sys.argv=['boards2.py',sys.argv[1],sys.argv[2],sys.argv[3]]
g=runpy.run_path('boards2.py');C,cols,mono,_svg=g['C'],g['cols'],g['mono'],g['_svg'];J=[]
for f in('../svg','../png'): os.makedirs(f,exist_ok=True)
for n,v in C.items():
    s=f'{n}-{v[0].lower().replace(" ","-")}'
    for k,it in(('logo',g['FU'](n)),('monogram',g['MK'](n)),('monogram-small',g['SM'](n))):
        if k=='monogram-small' and n not in(3,4,6): continue
        for c,q in(('on-dark',cols(v[3])),('on-light',cols(v[4])),('black',None),('white',None)):
            if q is None:
                q=('#000000' if c=='black' else '#FFFFFF',)*2; it2=[(p,r) for p,r in it if r<2]   # overlap stays open
            else: it2=it
            open(f'../svg/{s}-{k}-{c}.svg','w').write(_svg(it2,q,standalone=True,prec=1))
    J.append(dict(out=f'png/{s}-profile-1080.png',w=1080,h=1080,svg=f'<div style="background:{v[3][0]}">'+g['avatar'](n,1080,v[3],'border-radius:0;')+'</div>'))
json.dump(J,open(sys.argv[3],'w'))
