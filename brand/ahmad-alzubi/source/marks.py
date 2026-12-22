from geom import *
# ---------- THE AYN: wedge shared by apostrophe and every A ----------
def wedge(h=200,w=96):
    p=P();n=p.getPen()
    n.moveTo((w*.30,h*.93));n.lineTo((w,h));n.curveTo((w*.98,h*.62),(w*.62,h*.22),(w*.0,0));n.curveTo((w*.26,h*.32),(w*.36,h*.62),(w*.30,h*.93));n.closePath();return p
def A(w=640,thin=(80,58,74),thick=(112,86,104),wd=(226,112),wy=44,wx=0):
    c=w/2
    legs=U(stem(thin[0]/2,c-12,*thin),stem(w-thick[0]/2,c+10,*thick))
    ww=T(wedge(*wd),c-wd[1]/2+wx,wy)
    return legs,ww
V=(100,78,100);TH=54
def Hh(w=560): return U(stem(50,50,*V),stem(w-50,w-50,*V),rect(50,352-TH/2,w-50,352+TH/2))
def M(w=760): return U(stem(38,62,76,58,74),stem(w-50,w-72,*V),stem(w/2-6,78,60,84,106),stem(w/2+6,w-84,60,54,70))
def Dd(w=600): return U(stem(50,50,*V),D(bowl(50,w,0,700,.56,150),bowl(0,w-98,TH,700-TH,.56,190)))
def L(w=430): return U(stem(50,50,*V),arm(50,w,0,TH,88,'b'))
def Z(w=560):
    dg=stem(66,w-66,124,100,124);return U(dg,T(arm(-(w-6),-4,700,TH,86,"t"),0,0,-1,1),arm(4,w,0,TH,86,'b'))
def Uu(w=570):
    a=T(bowl(0,300,0,w),0,0)
    def u(x0,x1,b,k=.56):
        p=P();n=p.getPen();m=(x0+x1)/2;h=(x1-x0)/2;t=b+250
        n.moveTo((x0,350));n.lineTo((x0,t));n.curveTo((x0,t-250*k),(m-h*k,b),(m,b));n.curveTo((m+h*k,b),(x1,t-250*k),(x1,t));n.lineTo((x1,350));n.closePath();return p
    o=D(u(11,w-10,-12),u(11+78,w-10-58,TH-12))
    return U(stem(50,50,78,82,100,350,700),stem(w-39,w-39,58,62,78,350,700),X(o,rect(-5,-20,w+5,351)))
def B(w=510): return U(stem(50,50,*V),D(bowl(50,w-34,348-TH/2,700,.57,170),bowl(0,w-34-88,348+TH/2,700-TH,.57,205)),D(bowl(50,w,0,348+TH/2,.57,180),bowl(0,w-96,TH,348-TH/2,.57,215)))
def I(): return stem(50,50,*V)
def wordmark():
    legs,w=A();ap=T(wedge(),0,500)
    seq=[legs,Hh(),M(),legs,Dd(),legs,L(),Z(),Uu(),ap,B(),I()]
    gap=[62,118,70,54,300,62,40,62,96,58,96,124][:0] or [88,150,92,88,380,88,76,96,80,84,140]
    r=row(seq,gap);ink=[r[i] for i in range(12) if i!=9];gold=[r[9]]
    for i in(0,3,5): gold.append(T(w,r[i].bounds[0]-legs.bounds[0],0))
    return U(*ink),U(*gold)
def icon(): return A(760,(136,104,126),(190,152,174),(250,132),40,-4)

# ---------- 1 shared-stroke monogram ----------
def beak(x,y,w,h,t,up=1,right=1):
    """Bracketed vertical terminal growing out of a hairline: corner at x,y."""
    p=P();n=p.getPen();X_=lambda a:x-right*a;Y=lambda b:y+up*b
    n.moveTo((X_(0),Y(0)));n.lineTo((X_(0),Y(h)));n.curveTo((X_(w*.05),Y(h*.42)),(X_(w*.36),Y(t)),(X_(w),Y(t)));n.lineTo((X_(w),Y(0)));n.closePath();return p
def mono(hair=22,cy=236,heavy=156,leg=34,x0=60,x1=950,bh=160,bw=160,foot=1,split=0,serif=None):
    ax=476;f=lambda y:40+(320-40)*y/700
    e=(320+heavy)-ax
    hv=poly([(40,0),(40+heavy,0),(320+heavy,700),(320,700)])
    if split:
        yb=cy-hair
        hv=U(poly([(f(yb),yb),(f(yb)+heavy,yb),(320+heavy,700),(320,700)]),poly([(40,0),(40+leg,0),(f(yb+20)+leg,yb+20),(f(yb+20),yb+20)]))
    r=320+heavy;thin=poly([(724,0),(724+leg,0),(r,700),(r-leg*1.15,700)])
    ps=[hv,thin,rect(x0,700-hair,r-10,700),beak(x0,700,bw,bh,hair,-1,-1),rect(f(cy)+20,cy-hair,x1,cy),beak(x1,cy-hair,bw,bh,hair,1,1)]
    if foot:
        h=serif or hair*.82
        l=40+(leg if split else heavy)
        ps+=[rect(-26,0,l+66,h),rect(644,0,838,h)]
    return U(*ps)
# ---------- 3 one mass, one cut ----------
def cutA(W=820,t=50,yt=446,yb=178,reach=.66):
    """Solid A, divided in two by a single mitred Z incision. Diagonal runs parallel to the A's own left edge."""
    H=700;tri=poly([(0,0),(W,0),(W/2,H)]);k=(W/2)/H
    R=lambda y:W-k*y;L=lambda y:k*y
    xr=L(yt)+(R(yt)-L(yt))*reach;c=lambda y:xr-k*(yt-y)   # centre line of the diagonal
    tx=t*math.hypot(1,k);h=t/2
    z=U(poly([(-50,yt-h),(c(yt-h)+tx/2,yt-h),(c(yt+h)+tx/2,yt+h),(-50,yt+h)]),poly([(c(yb-h)-tx/2,yb-h),(W+50,yb-h),(W+50,yb+h),(c(yb+h)-tx/2,yb+h)]),
        poly([(c(yb-h)-tx/2,yb-h),(c(yb-h)+tx/2,yb-h),(c(yt+h)+tx/2,yt+h),(c(yt+h)-tx/2,yt+h)]))
    return D(tri,z)
# ---------- FINAL: Ayn Serif, twelve glyphs cut to match the monogram ----------
def serif_word(K=108,h=20,sl=58,track=0,ayn=(236,116)):
    slab=lambda xc,w,y:rect(xc-w/2-sl,y,xc+w/2+sl,y+h)
    def sA():
        w=640;ap=(322,714);tri=poly([(48,0),(w-14,0),ap]);k=(w-14-ap[0])/714
        hv=X(tri,poly([(w-14,0),ap,(ap[0]-K*1.12,714),(w-14-K*1.12,0)]))
        q=(ap[0]-48)/714;tn=X(tri,poly([(48,0),(48+h*1.35,0),(ap[0]+h*1.35,714),ap]))
        y=222;return U(hv,tn,rect(48+q*y+16,y,w-14-k*y-30,y+h),rect(0,0,48+h*1.35+62,h),rect(w-14-K*1.12-54,0,w+34,h))
    def sH():
        w=660;return U(rect(58,0,58+K,700),rect(w-58-K,0,w-58,700),rect(100,346,w-100,346+h),*[slab(x,K,y) for x in(58+K/2,w-58-K/2) for y in(0,700-h)])
    def sM():
        w=840;l=70;r=w-58-K;v=(l+r)/2+8
        return U(rect(l,0,l+h*1.2,700),rect(r,0,r+K,700),X(poly([(l,700),(l+K*1.14,700),(v+K*1.14,-12),(v,-12)]),poly([(l-99,712),(v+20-2*0,-12),(v+44,-12),(r+h*1.2+60,712)]) if 0 else poly([(0,-12),(v+30+(r-v)*0,-12),(r+h,700),(0,700)])),poly([(v+4,-12),(v+4+h*1.35,-12),(r+h,700),(r-h*.35,700)]),
          rect(l-62,0,l+h*1.2+62,h),slab(r+K/2,K,0),rect(l-62,700-h,l+60,700),rect(r,700-h,r+K+sl,700))
    def sD():
        w=690;return U(rect(58,0,58+K,700),D(bowl(100,w,0,700,.56,130),bowl(100,w-K*1.12,h,700-h,.6,170)),rect(0,0,120,h),rect(0,700-h,120,700))
    def sL():
        w=560;return U(rect(58,0,58+K,700),slab(58+K/2,K,700-h),rect(0,0,w,h),beak(w,0,150,216,h,1,1))
    def sZ():
        w=600;return U(poly([(14,0),(14+K*1.2,0),(w-14,700),(w-14-K*1.2,700)]),rect(34,700-h,w-20,700),beak(34,700,140,190,h,-1,-1),rect(20,0,w,h),beak(w,0,150,216,h,1,1))
    def sU():
        w=670;def_=lambda x0,x1,b,t,k:_u(x0,x1,b,t,k)
        o=D(def_(58,w-70,-14,262,.57),def_(58+K,w-70-h*1.3,h+8,262,.57))
        return U(rect(58,250,58+K,700),rect(w-70-h*1.3,250,w-70,700),X(o,rect(0,-30,w,262)),slab(58+K/2,K,700-h),rect(w-70-h*1.3-60,700-h,w-8,700))
    def sB():
        w=600;m=368;return U(rect(58,0,58+K,700),D(bowl(100,w-34,m-h/2,700,.57,150),bowl(100,w-34-K,m+h/2,700-h,.6,190)),D(bowl(100,w,0,m+h/2,.57,150),bowl(100,w-K*1.1,h,m-h/2,.6,190)),rect(0,0,120,h),rect(0,700-h,120,700))
    def sI(): return U(rect(58,0,58+K,700),slab(58+K/2,K,0),slab(58+K/2,K,700-h))
    ap=T(wedge(*ayn),0,700-ayn[0])
    seq=[sA(),sH(),sM(),sA(),sD(),sA(),sL(),sZ(),sU(),ap,sB(),sI()]
    gap=[44,62,52,50,300,44,52,66,38,64,74]
    return seq,[g+track for g in gap]
def _u(x0,x1,b,t,k):
    p=P();n=p.getPen();m=(x0+x1)/2;w=(x1-x0)/2;q=t-b
    n.moveTo((x0,t+80));n.lineTo((x0,t));n.curveTo((x0,t-q*k),(m-w*k,b),(m,b));n.curveTo((m+w*k,b),(x1,t-q*k),(x1,t));n.lineTo((x1,t+80));n.closePath();return p
def final_word(track=60,wordgap=1.5,**k):
    seq,g=serif_word(track=track,**k);r=row(seq,g);return U(*[p for i,p in enumerate(r) if i!=9]),r[9]
def final_stack(track=40,lead=250,**k):
    """AHMAD over ALZU'BI, the first line opened up until both lines share one width."""
    seq,g=serif_word(track=track,**k);b=row(seq[5:],g[5:]);W=b[-1].bounds[2]
    a=row(seq[:5],g[:4]);e=(W-a[-1].bounds[2])/4;a=row(seq[:5],[q+e for q in g[:4]])
    return U(*[T(p,0,700+lead) for p in a],*[p for i,p in enumerate(b) if i!=4]),b[4]
AYN=T(wedge(236,116),694,464)
def final_mark(cut='display'):
    o=dict(display=dict(hair=20,leg=26,heavy=156),text=dict(hair=34,leg=46,heavy=166,bh=170),micro=dict(hair=56,leg=76,heavy=184,bh=190,bw=150,cy=250))[cut]
    m=mono(split=1,**o);w=dict(display=(236,116),text=(250,130),micro=(270,164))[cut]
    return m,T(wedge(*w),dict(display=694,text=694,micro=700)[cut],700-w[0])
