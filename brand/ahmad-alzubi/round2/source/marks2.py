from geom import *
from type2 import *
import numpy as np
def ell(cx,cy,rx,ry=None):
    ry=ry or rx;k=.5522848;p=P();n=p.getPen()
    n.moveTo((cx+rx,cy));n.curveTo((cx+rx,cy+ry*k),(cx+rx*k,cy+ry),(cx,cy+ry));n.curveTo((cx-rx*k,cy+ry),(cx-rx,cy+ry*k),(cx-rx,cy));n.curveTo((cx-rx,cy-ry*k),(cx-rx*k,cy-ry),(cx,cy-ry));n.curveTo((cx+rx*k,cy-ry),(cx+rx,cy-ry*k),(cx+rx,cy));n.closePath();return p
def line(p,q,t):
    dx,dy=q[0]-p[0],q[1]-p[1];L=math.hypot(dx,dy);a,b=-dy/L*t/2,dx/L*t/2
    return poly([(p[0]+a,p[1]+b),(q[0]+a,q[1]+b),(q[0]-a,q[1]-b),(p[0]-a,p[1]-b)])
def place(gl,gaps,order=None): return row(gl,gaps)
def flat(ps): return U(*ps)
# ------------------------------------------------ 1 ARCADE: one arch builds every letter
def arch(x0,x1,y0,y1,t,up=True):
    """Portal: two legs and a full round head (up) or foot (down)."""
    def sol(a,b,lo,hi):
        r=(b-a)/2
        return U(rect(a,lo,b,hi-r),X(ell((a+b)/2,hi-r,r),rect(a,hi-r-1,b,hi))) if up else U(rect(a,lo+r,b,hi),X(ell((a+b)/2,lo+r,r),rect(a,lo,b,lo+r+1)))
    return D(sol(x0,x1,y0,y1),sol(x0+t,x1-t,y0-(9 if up else -t),y1-(t if up else -9)))
def arcade(t=92,H=1000,w=350):
    m=430
    A=U(arch(0,w,0,H,t),rect(t-5,250,w-t+5,250+t))
    Hh=U(arch(0,w,0,m+t,t),rect(0,0,t,H),rect(w-t,0,w,H))
    M=U(arch(0,w-20,0,H,t),arch(w-20-t,2*(w-20)-t,0,H,t))
    r=w/2
    def bowl_(y0,y1,w=w):
        q=min(w/2,(y1-y0)/2)
        so=lambda a,b,lo,hi,q:U(rect(a,lo,b-q,hi),rect(a,lo+q,b,hi-q) if hi-q>lo+q else rect(a,lo,a+1,hi),ell(b-q,lo+q,q),ell(b-q,hi-q,q))
        return D(so(0,w,y0,y1,q),so(t,w-t,y0+t,y1-t,q-t))
    Dd=bowl_(0,H);B=U(rect(0,0,t,H),bowl_(0,m+t+46),bowl_(m+46,H,w-26))
    L=U(rect(0,0,t,H),rect(0,0,w-70,t))
    # Z: arch head turning through a straight diagonal into a flat threshold
    Z=U(rect(0,H-t,w,H),rect(0,0,w,t),poly([(0,t-1),(t*1.12,t-1),(w,H-t+1),(w-t*1.12,H-t+1)]))
    Uu=arch(0,w,0,H,t,False);I=rect(0,0,t,H)
    ap=T(X(D(ell(0,0,150),ell(0,0,150-t)),rect(0,-150,150,0)),0,H)
    return dict(A=A,H=Hh,M=M,D=Dd,L=L,Z=Z,U=Uu,q=ap,B=B,I=I)
def c1(track=62):
    g=arcade();r=row([g[c] for c in 'AHMADALZUqBI'],[track]*4+[250]+[track,40,track,track-14,track-14,track]);return r
def m1():
    """Portal within portal: the outer arch is the A, the Z is the threshold inside it."""
    t=84;W=700;o=arch(0,W,0,1000,t);i0,i1=t+66,W-t-66
    z=U(rect(i0,0,i1,t),rect(i0,430-t,i1,430),poly([(i0,t-1),(i0+t*1.35,t-1),(i1,431-t),(i1-t*1.35,431-t)]))
    return [(o,0),(z,1)]
# ------------------------------------------------ 2 TWO POINTS: Swiss
def c2():
    f=font('inter-tight','600-normal');sq=132
    a=[p for _,p in setx(f,'Ahmad',-4)]
    b=[];g=glyph(f,'ı' if 'ı' and ord('ı') in f.getBestCmap() else 'i')[0]
    raw=setx(f,'Alzu',-4);b=[p for _,p in raw];x=b[-1].bounds[2]
    s1=rect(x+44,700-sq,x+44+sq,700);bb=glyph(f,'b')[0];bb=T(bb,x+44+sq+44-bb.bounds[0]);ix=bb.bounds[2]+40
    stem_=rect(ix,0,ix+sq,glyph(f,'x')[0].bounds[3]);s2=rect(ix,700-sq,ix+sq,700)
    # the A's of both lines share an edge; the second line drops by a fixed module
    lead=-960
    return [(U(*a,*[T(p,0,lead) for p in b],T(bb,0,lead),T(stem_,0,lead)),0),(U(T(s1,0,lead),T(s2,0,lead)),1)]
def m2():
    """Chessboard: the two square points grow to the size of the initials."""
    f=font('inter-tight','600-normal');M_=820;c=[]
    def cell(ch,x,y):
        g=glyph(f,ch,560)[0];b=g.bounds;return T(g,x+M_/2-(b[0]+b[2])/2,y+M_/2-280)
    return [(U(cell('A',0,M_),cell('Z',M_,0)),0),(U(rect(M_,M_,2*M_,2*M_),rect(0,0,M_,M_)),1)]
# ------------------------------------------------ 3 PLUMB: hairline
def thin(t=15):
    H=700
    A=U(line((0,0),(300,H),t),line((600,0),(300,H),t),rect(72,150,528,150+t))
    Hh=U(rect(0,0,t,H),rect(500-t,0,500,H),rect(0,150,500,150+t))
    M=U(rect(0,0,t,H),rect(720-t,0,720,H),line((t/2,H),(360,150),t),line((720-t/2,H),(360,150),t))
    o=lambda R,cx:D(X(ell(cx,350,R),rect(cx,-20,cx+R+9,720)),ell(cx,350,R-t))
    Dd=U(rect(0,0,t,H),rect(0,0,200,t),rect(0,H-t,200,H),o(350,199))
    L=U(rect(0,0,t,H),rect(0,0,360,t));Z=U(rect(0,H-t,560,H),rect(0,0,560,t),line((8,t/2),(552,H-t/2),t))
    Uu=U(rect(0,250,t,H),rect(500-t,250,500,H),D(X(ell(250,250,250),rect(-5,-5,505,251)),ell(250,250,250-t)))
    b=lambda y0,y1,x:D(X(ell(x,(y0+y1)/2,(y1-y0)/2),rect(x,y0-5,x+400,y1+5)),ell(x,(y0+y1)/2,(y1-y0)/2-t))
    B=U(rect(0,0,t,H),rect(0,0,260,t),rect(0,H-t,210,H),rect(0,330,260,330+t),b(0,330+t,259),b(330,H,209))
    return dict(A=A,H=Hh,M=M,D=Dd,L=L,Z=Z,U=Uu,B=B,I=rect(0,0,t,H),q=rect(0,H-190,t,H))
def c3(t=15):
    g=thin(t);r=row([g[c] for c in 'AHMADALZUqBI'],[140,170,110,120,420,110,90,150,100,100,170])
    L=r[6].bounds;I=r[11].bounds;D_=r[4].bounds;h=r[1].bounds
    ext=[rect(h[0],-900,h[0]+t,1),rect(L[0],699,L[0]+t,1600),rect(I[0],-900,I[0]+t,1)]
    return [(U(*[p for i,p in enumerate(r) if i!=9],*ext),0),(r[9],1)]
def m3(t=17):
    W=560;H=1700
    return [(U(line((0,0),(W/2,H),t),line((W,0),(W/2,H),t),rect(45,300-t,W-45,300),line((W-50,300-t/2),(8,t/2),t),rect(0,0,W,t)),0)]
# ------------------------------------------------ 4 INTAGLIO: engraved line
def intaglio(n=34,W=1000,H=1200,lo=.17,hi=.90,wave=30,letter='AZ'):
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.new('L',(W,H),0);dr=ImageDraw.Draw(im);fl=lambda pts,c:dr.polygon([(x,H-y) for x,y in pts],fill=c)
    fl([(500,1130),(930,80),(720,80),(500,660),(280,80),(70,80)],255) if letter=='A' else None
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(16)),float)/255
    p=H/n;out=[]
    for i in range(n):
        y0=(i+.5)*p;xs=np.linspace(0,W,97);yc=y0+wave*np.sin(xs/W*2*np.pi*1.5)
        v=np.array([a[int(np.clip(H-1-y,0,H-1)),int(min(x,W-1))] for x,y in zip(xs,yc)]);h=(lo+(hi-lo)*v)*p/2
        out.append(poly(list(zip(xs,yc+h))+list(zip(xs,yc-h))[::-1]))
    r=P();[q.draw(r.getPen()) for q in out];return r
def m4(n=34,**k): return [(intaglio(n,letter='A',**k),0)]
def c4():
    f=font('castoro-titling','400-normal');tx=setx(f,'A. ALZU’BI',70,kern={'LZ':-20,'’B':-10,'U’':-10});it=U(*[p for _,p in tx]);b=it.bounds
    m=m4()[0][0];k=1.25;return [(T(m,-1000*k/2,640,k),0),(T(it,-(b[0]+b[2])/2*.62,0,.62),0)]
# ------------------------------------------------ 5 MASTHEAD: two voices, overprinted
def c5():
    a=U(*[p for _,p in setx(font('league-gothic','400-normal'),'AHMAD',6,cap=1500)])
    b=U(*[p for _,p in setx(font('fraunces','300-italic'),'Alzu’bi',-8,cap=960)]);A=a.bounds;k=1
    b=T(b,A[0]+430-b.bounds[0],-330);ov=X(a,b)
    return [(D(a,b),0),(D(b,a),1),(ov,2)]
def m5():
    a=glyph(font('league-gothic','400-normal'),'A',1500)[0];z=glyph(font('fraunces','300-italic'),'z',1750)[0];zb=z.bounds;ab=a.bounds
    z=T(z,(ab[0]+ab[2])/2-(zb[0]+zb[2])/2+120,120);return [(D(a,z),0),(D(z,a),1),(X(a,z),2)]
# ------------------------------------------------ 6 EIGHTFOLD: eight As make a star
def m6(t=58,r=390,h=540):
    w=2*r*math.tan(math.pi/8)
    a=lambda t:D(poly([(-w/2,r),(w/2,r),(0,r+h)]), 0) if 0 else None
    ap=r+h;ux,uy=w/2/h*90,90;L=lambda sx:line((sx*(w/2+ux),r-uy),(-sx*ux*.0,ap),t)
    cut=poly([(-w,r-0),(w,r-0),(0,ap+600)])
    one=U(L(-1),L(1),rect(-w/2*.70,r+h*.30-t/2,w/2*.70,r+h*.30+t/2))
    wedge_=poly([(0,0),(-2000*math.tan(math.pi/8),2000),(2000*math.tan(math.pi/8),2000)]);one=X(one,U(wedge_))
    R=[T(one,rot=45*i) for i in range(8)]
    return [(U(*R[1:]),0),(R[0],1)]
def c6():
    f=font('cormorant-upright','500-normal');tx=U(*[p for _,p in setx(f,'Ahmad Alzu’bi',16)]);b=tx.bounds;k=.92
    s=[(T(p,(b[0]+b[2])/2*k,1850),r) for p,r in m6()];return s+[(T(tx,0,0,k),0)]
# ------------------------------------------------ 7 CATWALK: contrast turned on its side
def rev(S_=172,h=24):
    H=700;top=lambda a,b:rect(a,H-S_,b,H);bot=lambda a,b:rect(a,0,b,S_)
    A=U(top(170,430),bot(0,250),bot(350,600),line((125,S_-2),(272,H-S_+2),h),line((475,S_-2),(328,H-S_+2),h),rect(170,300,430,300+h))
    Hh=U(*[f(a,b) for f in(top,bot) for a,b in((0,250),(340,590))],rect(113,1,113+h,H-1),rect(453,1,453+h,H-1),rect(120,350-h/2,460,350+h/2))
    M=U(top(0,250),top(490,740),bot(0,230),bot(510,740),rect(100,1,100+h,H-1),rect(616,1,616+h,H-1),line((205,H-S_+4),(370,120),h),line((535,H-S_+4),(370,120),h))
    def bw(x0,x1,y0,y1,s1,s0): return D(bowl(x0,x1,y0,y1,.6,(x1-x0)*.42),bowl(x0+20,x1-h*1.5,y0+s0,y1-s1,.6,(x1-x0)*.36))
    Dd=U(rect(100,1,100+h,H-1),rect(0,0,130,S_),rect(0,H-S_,130,H),D(bw(100,600,0,H,S_,S_),rect(100,S_,123,H-S_)))
    L=U(top(0,250),rect(113,1,113+h,H-1),bot(0,470));Z=U(top(0,530),bot(0,540),line((70,S_-3),(470,H-S_+3),h))
    o=D(U(rect(113,250,593-13,H-1),X(ell(346.5,250,233.5,264),rect(100,-20,600,251))),U(rect(113+h,300,580-h,H+5),X(ell(346.5,300,233.5-h,300-S_),rect(100,-20,600,301))))
    Uu=U(top(0,250),top(450,700),o)
    B=U(rect(100,1,100+h,H-1),rect(0,0,130,S_),rect(0,H-S_,130,H),D(bw(100,520,336,H,S_,60),rect(100,400,123,H-S_)),D(bw(100,570,0,396,60,S_),rect(100,S_,123,340)))
    I=U(top(0,250),bot(0,250),rect(113,1,113+h,H-1));q=rect(0,H-S_,96,H)
    return dict(A=A,H=Hh,M=M,D=Dd,L=L,Z=Z,U=Uu,B=B,I=I,q=U(q,poly([(48,H-S_+1),(96,H-S_+1),(40,H-S_-96),(24,H-S_-96)])))
def c7(gap=30):
    g=rev();a=row([g[c] for c in 'AHMAD'],[gap]*4);b=row([g[c] for c in 'ALZUqBI'],[gap,gap,gap,gap,gap,gap]);W=b[-1].bounds[2];e=(W-a[-1].bounds[2])/4
    a=row([g[c] for c in 'AHMAD'],[gap+e]*4) if e>=0 else a
    return [(U(*[T(p,0,790) for p in a],*b),0)]
def m7():
    g=rev();return [(U(T(g['A'],0,790),T(g['Z'],0,0,600/540,1)),0)]
# ------------------------------------------------ 8 MONOLITH: letters as cut blocks
def mono8(s=34):
    H=700;v=lambda x,a,b:rect(x-s/2,a,x+s/2,b)
    A=D(poly([(0,0),(620,0),(620,440),(470,H),(150,H),(0,440)]),v(310,-5,190),v(310,300,520))
    Hh=D(rect(0,0,560,H),v(280,-5,300),v(280,400,H+5))
    M=D(rect(0,0,760,H),v(235,-5,430),v(525,-5,430),poly([(380-60,H+5),(380+60,H+5),(380,430)]))
    Dd=D(U(rect(0,0,301,H),X(ell(300,350,320,350),rect(300,0,640,H))),v(290,170,530))
    L=D(rect(0,0,500,H),rect(270,250,505,H+5));Z=D(rect(0,0,580,H),poly([(-5,470),(330,470),(330-0,470+s),(-5,470+s)]),poly([(250,230-s),(585,230-s),(585,230),(250,230)]))
    Uu=D(U(rect(0,300,580,H),X(ell(290,300,290,300),rect(0,-5,580,301))),v(290,250,H+5))
    B=D(U(rect(0,0,341,H),X(ell(340,525,220,175),rect(340,350,600,H)),X(ell(340,180,260,180),rect(340,0,610,360))),rect(210,520,390,520+s),rect(210,165,400,165+s))
    return dict(A=A,H=Hh,M=M,D=Dd,L=L,Z=Z,U=Uu,B=B,I=rect(0,0,240,H),q=poly([(0,H),(150,H),(150,H-120),(70,H-260),(0,H-260)]))
def c8(g_=34):
    g=mono8();b=row([g[c] for c in 'ALZUqBI'],[g_]*6);W=b[-1].bounds[2];a=row([g[c] for c in 'AHMAD'],[g_]*4);k=W/a[-1].bounds[2]
    return [(U(*[T(p,0,700+g_,k) for p in a]),0),(U(*b),0)]
def m8():
    g=mono8();return [(T(g['A'],0,0),0),(T(g['Z'],620+34,0),0)]
# ------------------------------------------------ 9 ELEMENTS: closed counters become solids
def elem(t=104):
    x=500;as_=760;R=x/2
    A=poly([(0,0),(700,0),(350,as_)]);disc=ell(R,R,R)
    a=U(disc,rect(x-t,0,x,x));d_=U(disc,rect(x-t,0,x,as_));b=U(disc,rect(0,0,t,as_))
    def hump(w): return D(U(rect(0,0,w,x-w/2),X(ell(w/2,x-w/2,w/2),rect(0,x-w/2-1,w,x+5))),U(rect(t,-5,w-t,x-w/2),X(ell(w/2,x-w/2,w/2-t),rect(0,x-w/2-1,w,x+5))))
    h=U(hump(430),rect(0,0,t,as_));m=U(hump(400),T(hump(400),400-t),rect(0,0,t,x));u=T(U(hump(430),rect(0,0,t,x)),430,x,-1,-1)
    z=U(rect(0,x-t,430,x),rect(0,0,430,t),poly([(0,t-1),(t*1.35,t-1),(430,x-t+1),(430-t*1.35,x-t+1)]))
    l=rect(0,0,t,as_);i=U(rect(0,0,t,x),ell(t/2,as_-t*.62,t*.62));q=X(ell(0,as_,190),rect(0,as_-190,190,as_))
    return dict(A=A,h=h,m=m,a=a,d=d_,l=l,z=z,u=u,b=b,i=i,q=q)
def c9():
    g=elem();r=row([g[c] for c in 'AhmadAlzuqbi'],[10,64,46,46,300,10,62,52,54,54,40]);S_=[0,5,9]
    return [(U(*[p for i,p in enumerate(r) if i not in S_]),0),(U(*[r[i] for i in S_]),1)]
def m9():
    g=elem();return [(T(g['z'],724,0),0),(U(g['A'],T(g['q'],724+430-190+0,0)),1)]
def small(n):
    """Drawings for under 48 px, where a concept needs one."""
    return m3(44) if n==3 else m4(11,lo=.10,hi=1.0,wave=0) if n==4 else m6(t=96) if n==6 else mark(n)
def full_small(n):
    """Name lockup for small settings."""
    return c3(34) if n==3 else full(n)
def full(n): return [(flat(c1()),0)] if n==1 else [c2,c3,c4,c5,c6,c7,c8,c9][n-2]()
def mark(n): return [m1,m2,m3,m4,m5,m6,m7,m8,m9][n-1]()
