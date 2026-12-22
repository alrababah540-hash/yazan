"""Vector primitives. Units: y-up, cap height 700."""
import pathops, math
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
P=pathops.Path
def poly(pts):
    p=P();n=p.getPen();n.moveTo(pts[0]);[n.lineTo(q) for q in pts[1:]];n.closePath();return p
def U(*ps):
    r=P();ps[0].draw(r.getPen());r.simplify(fix_winding=True)
    for p in ps[1:]: r=pathops.op(r,p,pathops.PathOp.UNION)
    return r
def D(a,*bs): return pathops.op(a,U(*bs),pathops.PathOp.DIFFERENCE)
def X(a,b): return pathops.op(a,b,pathops.PathOp.INTERSECTION)
def T(p,dx=0,dy=0,s=1,sy=None,rot=0):
    sy=s if sy is None else sy;c,k=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    r=P();p.draw(TransformPen(r.getPen(),(s*c,s*k,-sy*k,sy*c,dx,dy)));return r
def rect(x0,y0,x1,y1): return poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def stem(xb,xt,wb,wm,wt,yb=0,yt=700):
    """Flared stroke: widths are horizontal, waist at mid-height."""
    m=(xb+xt)/2;p=P();n=p.getPen();ym=(yb+yt)/2
    L0,L1=xb-wb/2,xt-wt/2;R0,R1=xb+wb/2,xt+wt/2
    n.moveTo((L0,yb));n.qCurveTo((2*(m-wm/2)-(L0+L1)/2,ym),(L1,yt));n.lineTo((R1,yt))
    n.qCurveTo((2*(m+wm/2)-(R0+R1)/2,ym),(R0,yb));n.closePath();return p
def arm(x0,x1,y,h0,h1,at='c'):
    """Horizontal arm growing from h0 to h1. at: which edge stays flat (t/b/c)."""
    p=P();n=p.getPen()
    if at=='t': n.moveTo((x0,y));n.lineTo((x1,y));n.lineTo((x1,y-h1));n.qCurveTo(((x0+x1)/2,y-h0),(x0,y-h0))
    elif at=='b': n.moveTo((x0,y));n.lineTo((x1,y));n.lineTo((x1,y+h1));n.qCurveTo(((x0+x1)/2,y+h0),(x0,y+h0))
    else: return rect(x0,y-h0/2,x1,y+h0/2)
    n.closePath();return p
def bowl(x0,x1,y0,y1,k=.6,sx=0):
    """Closed D shape: flat at x0, straight run sx, round to x1."""
    p=P();n=p.getPen();m=(y0+y1)/2;a=x0+sx;w=x1-a;h=(y1-y0)/2
    n.moveTo((x0,y0));n.lineTo((a,y0));n.curveTo((a+w*k,y0),(x1,m-h*k),(x1,m));n.curveTo((x1,m+h*k),(a+w*k,y1),(a,y1));n.lineTo((x0,y1));n.closePath();return p
def _n(v,k):
    s='%.*f'%(k,v)
    s=s.rstrip('0').rstrip('.') if '.' in s else s
    return '0' if s in('-0','') else s
def d(p,H=700,prec=1):
    """SVG path data, flipped to y-down with cap line at 0."""
    s=SVGPathPen(None,ntos=lambda v:_n(v,prec));p.draw(TransformPen(s,(1,0,0,-1,0,H)));return s.getCommands()
def row(items,gaps):
    """items: paths, gaps: optical space between consecutive bounds."""
    x=0;out=[]
    for i,p in enumerate(items):
        b=p.bounds;out.append(T(p,x-b[0],0));x+=b[2]-b[0]+(gaps[i] if i<len(gaps) else 0)
    return out
