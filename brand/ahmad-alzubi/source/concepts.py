from marks import *
from editorial import *
from signature import *
from functools import lru_cache
def bnd(it):
    b=[p.bounds for p,_ in it];return min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b)
def mv(it,dx=0,dy=0,s=1): return [(T(p,dx,dy,s),r) for p,r in it]
def over(top,bot,width,gap):
    """Centre `top` above `bot`; bot scaled to `width`."""
    b=bnd(bot);k=width/(b[2]-b[0]);bot=mv(bot,-(b[0]+b[2])/2*k,-b[3]*k-gap,k);t=bnd(top)
    return mv(top,-(t[0]+t[2])/2,0)+bot
K={'MA':-30,'AD':-20,'AH':-20,'AL':-20,'LZ':-20,'U’':-20,'’B':-20}
def nm(f,w,gap,space): return [(U(*text(font(f,w),'AHMAD ALZU’BI',gap,kern=K,space=space)),0)]
@lru_cache(None)
def prim(n):
    if n==1: return over([(mono(),0)],nm('italiana',400,190,420),1560,250)
    if n==2: a,b=wordmark();return [(a,0),(b,1)]
    if n==3: return over([(cutA(),0)],nm('jost',500,230,460),1500,250)
    if n==4: return [(p,0) for p in editorial()]
    if n==5:
        a,b=signature();t=nm('hanken-grotesk',400,260,520);q=bnd(t);k=1330/(q[2]-q[0]);return [(a,0),(b,1)]+[(p,2) for p,_ in mv(t,1560,150,k)]
    if n==6: m,a=final_mark();w,p=final_word();return over([(m,0),(a,1)],[(w,0),(p,1)],2150,270)
    if n==7: # horizontal
        m,a=final_mark();w,p=final_stack();q=[(w,0),(p,1)];b=bnd(q);k=700/(b[3]-b[1]);return [(m,0),(a,1)]+mv(q,1160,-b[1]*k,k)
    if n==8: w,p=final_word();return [(w,0),(p,1)]
    if n==9: # text cut, one line
        w,p=final_word(h=36,K=118,track=84,ayn=(300,172));return [(w,0),(p,1)]
@lru_cache(None)
def sym(n,cut='display'):
    if n==1: return [(mono(),0)]
    if n==2: a,b=icon();return [(a,0),(b,1)]
    if n==3: return [(cutA(),0)]
    if n==4:
        A_=editorial()[0];x=A_.bounds[2];return [(A_,0),(rect(x-330,840,x+560,880),0),(rect(x+60,0,x+560,40),0)]
    if n==5: a,b=signature(1500);return [(a,0),(b,1)]
    if n==6: m,a=final_mark(cut);return [(m,0),(a,1)]
def svg(it,cols,w=None,h=None,label="Ahmad Alzu'bi",pad=0,prec=1,standalone=False,bg=None,style=''):
    b=bnd(it);x0,y0,x1,y1=b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad;W,H=x1-x0,y1-y0
    if w is None and h is None: w=W
    if w is None: w=h*W/H
    if h is None: h=w*H/W
    if not standalone and max(W/w,H/h)>8: prec=0
    seen={}
    for p,r in it: seen.setdefault(cols[r],[]).append(d(p,0,prec))
    body=''.join(f'<path fill="{c}" d="{"".join(v)}"/>' for c,v in seen.items())
    vb=f'{x0:.1f} {-y1:.1f} {W:.1f} {H:.1f}'
    r=f'<rect x="{x0:.1f}" y="{-y1:.1f}" width="{W:.1f}" height="{H:.1f}" fill="{bg}"/>' if bg else ''
    ns='xmlns="http://www.w3.org/2000/svg" ' if standalone else ''
    return f'<svg {ns}role="img" aria-label="{label}" width="{w:.0f}" height="{h:.0f}" viewBox="{vb}" style="display:block;flex:none;{style}">{r}{body}</svg>'
