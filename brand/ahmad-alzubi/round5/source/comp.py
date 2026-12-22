from geom import *
def bnd(it):
    b=[p.bounds for p,_ in it];return min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b)
def mv(it,dx=0,dy=0,s=1): return [(T(p,dx,dy,s),r) for p,r in it]
def svg(it,cols,w=None,h=None,label="Ahmad Alzu'bi",pad=0,prec=1,standalone=False,bg=None,style=''):
    b=bnd(it);x0,y0,x1,y1=b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad;W,H=x1-x0,y1-y0
    if w is None and h is None: w=W
    if w is None: w=h*W/H
    if h is None: h=w*H/W
    if not standalone and max(W/w,H/h)>8: prec=0
    if len(it)==1 and len(list(it[0][0].segments))>2000: prec=0
    seen={}
    for p,r in it: seen.setdefault(cols[r],[]).append(d(p,0,prec))
    body=''.join(f'<path fill="{c}" d="{"".join(v)}"/>' for c,v in seen.items())
    vb=f'{x0:.1f} {-y1:.1f} {W:.1f} {H:.1f}'
    r=f'<rect x="{x0:.1f}" y="{-y1:.1f}" width="{W:.1f}" height="{H:.1f}" fill="{bg}"/>' if bg else ''
    ns='xmlns="http://www.w3.org/2000/svg" ' if standalone else ''
    return f'<svg {ns}role="img" aria-label="{label}" width="{w:.0f}" height="{h:.0f}" viewBox="{vb}" style="display:block;flex:none;{style}">{r}{body}</svg>'
