"""Lift the two official logos, as vector paths, untouched, out of the IMKAN fact sheet page (pdftocairo SVG)."""
import re,sys
src=open(sys.argv[1]).read(); out=sys.argv[2]
P=re.findall(r'<path [^>]*fill="rgb\(100%, 100%, 100%\)"[^>]*? d="([^"]+)"[^>]*/>',src)
def bb(d):
    n=list(map(float,re.findall(r'-?\d+\.?\d*',d))); return min(n[::2]),min(n[1::2]),max(n[::2]),max(n[1::2])
seen=set(); G={'project':[],'developer':[]}
for d in P:
    if d in seen: continue
    seen.add(d); b=bb(d)
    if b[3]<90: G['project'].append((d,b))
    elif 270<b[1]<330: G['developer'].append((d,b))
for k,v in G.items():
    x0=min(b[0] for _,b in v)-2;y0=min(b[1] for _,b in v)-2;x1=max(b[2] for _,b in v)+2;y1=max(b[3] for _,b in v)+2
    open(f'{out}/logo_{k}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.2f} {y0:.2f} {x1-x0:.2f} {y1-y0:.2f}" width="{(x1-x0)*6:.0f}" height="{(y1-y0)*6:.0f}">'+''.join(f'<path fill="#fff" d="{d}"/>' for d,_ in v)+'</svg>'); print(k,len(v),round(x1-x0),round(y1-y0))
