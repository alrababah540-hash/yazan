"""Round 5: solid, chiselled names in platinum (P) and gold (G). Each part: (path, metal, kind); 'cut' = sharp facets, 'pour' = rounded handwriting."""
import io,hands
from hands import *
import sign
WT={'anton':400,'kanit':800,'archivo-black':400,'syne':800,'cinzel':900,'big-shoulders-display':900,'montserrat':900}
@lru_cache(None)
def load(n):
    f=TTFont(f'{F}/{n}/package/files/{n}-latin-{WT.get(n,400)}-normal.woff2');f.flavor=None;b=io.BytesIO();f.save(b);return f,hb.Font(hb.Face(b.getvalue()))
sign.load=load
def row(n,s,w=None,h=None,x=0,y=0,track=0,close=0):
    """Capitals as one row, scaled to width w (or cap height h), left edge x, baseline y. Returns [(char, path)]."""
    r=write(n,s,1000);sh=0;o=[]
    for i,(c,p) in enumerate(r):
        if c=='’': sh-=close
        o.append((c,T(p,i*track+sh)));
        if c=='’': sh-=close
    b=U(*[p for _,p in o]).bounds;cap=write(n,'H',1000)[0][1].bounds;k=w/(b[2]-b[0]) if w else h/cap[3]
    return [(c,T(p,x-b[0]*k,y,k)) for c,p in o],k*cap[3]
ps=lambda r,skip='':[p for c,p in r if c not in skip]
ap=lambda r:[p for c,p in r if c=='’']
def ingot():
    a,ha=row('anton','AHMAD',w=2000,track=14);b,hb_=row('anton','ALZU’BI',w=2000,track=14,close=12)
    b=[(c,T(p,0,-hb_-70)) for c,p in b];return [(U(*ps(a)),'P','cut'),(U(*ps(b)),'G','cut')]
def rows(n,tot,g,x1,x2,close,t=22):
    """HMAD over LZU'BI, natural spacing plus t: the two heights are solved so both rows end on the same right edge."""
    f=lambda w,h,x,y,c:U(*[T(p,i*t) for i,(_,p) in enumerate(row(n,w,h=h,x=x,y=y,close=c)[0])])
    w=lambda s_,c:(lambda b:b[2]-b[0])(U(*ps(row(n,s_,h=1000,close=c)[0])).bounds)/1000
    r1,r2=w('HMAD',0),w('LZU’BI',close);h2=(x1-x2+r1*(tot-g)-2*t)/(r1+r2);return [f('HMAD',tot-g-h2,x1,h2+g,0),f('LZU’BI',h2,x2,0,close)]
def pillar():
    """One solid A, two lines tall, starts both names."""
    n='kanit';h=600;g=80;A=row(n,'A',h=2*h+g)[0][0][1];x=A.bounds[2]
    a,b=rows(n,2*h+g,g,x-175,x+45,10);return [(A,'G','cut'),(a,'P','cut'),(b,'P','cut')]
def hand():
    """The handwritten A in gold, the rest in solid platinum."""
    n='archivo-black';h=560;g=90;A=write(N,'A',2350)[0][1];x=A.bounds[2]
    a,b=rows(n,2*h+g,g,x-120,x+50,8);return [(a,'P','cut'),(b,'P','cut'),(A,'G','pour')]
def stride():
    """Wide solid letters, underlined with the gold stroke from the approved signature."""
    a,ha=row('syne','AHMAD',w=2300,track=6);b,hb_=row('syne','ALZU’BI',w=2300,close=10);b=[(c,T(p,0,-hb_-85)) for c,p in b];y=-hb_-85
    l=stroke([[(-60,y-250),(700,y-150),(1500,y-105),(2480,y-60)]],95,50,40,(.03,.55));return [(U(*ps(a),*ps(b)),'P','cut'),(l,'G','pour')]
def roman():
    a,ha=row('cinzel','AHMAD',w=2200);b,hb_=row('cinzel','ALZU’BI',w=2200,close=20);b=[(c,T(p,0,-hb_-150)) for c,p in b]
    return [(U(*ps(a),*ps(b,'’')),'P','cut'),(U(*ap(b)),'G','cut')]
def signed():
    """Handwritten Ahmad signed across the top of a solid ALZU'BI."""
    b,h=row('big-shoulders-display','ALZU’BI',w=2300,track=20,close=10);a=T(U(*word(N,'Ahmad',830)),rot=5);q=a.bounds;a=T(a,1150-(q[0]+q[2])/2,h-215-q[1])
    return [(U(*ps(b)),'P','cut'),(a,'G','pour')]
def icon():
    """Profile picture: gold handwritten A, solid platinum Z."""
    A=write(N,'A',1500)[0][1];q=A.bounds;z=row('archivo-black','Z',h=640,x=q[2]+25,y=0)[0][0][1];return [(z,'P','cut'),(A,'G','pour')]
V={'hand':hand(),'ingot':ingot(),'pillar':pillar(),'signed':signed(),'stride':stride(),'roman':roman(),'icon':icon()}
