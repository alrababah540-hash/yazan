"""Round 3: signatures. Script faces (SIL OFL) shaped with HarfBuzz, then re-spaced, sloped and finished with pen strokes."""
import io,os
import uharfbuzz as hb
from functools import lru_cache
from fontTools.ttLib import TTFont
from pen import *
F=os.environ.get('FONTS','/tmp/claude-0/s/169535855503/scratchpad/fonts')
@lru_cache(None)
def load(n):
    f=TTFont(f'{F}/{n}/package/files/{n}-latin-400-normal.woff2');f.flavor=None;b=io.BytesIO();f.save(b);return f,hb.Font(hb.Face(b.getvalue()))
def write(n,s,size=1000):
    """[(char, path)] at `size` units per em."""
    f,h=load(n);k=size/f['head'].unitsPerEm;u=hb.Buffer();u.add_str(s);u.guess_segment_properties();hb.shape(h,u);gs=f.getGlyphSet();o=f.getGlyphOrder();x=0;r=[]
    for i,q in zip(u.glyph_infos,u.glyph_positions):
        p=P();gs[o[i.codepoint]].draw(p.getPen(glyphSet=gs));p.simplify(fix_winding=True)
        if s[i.cluster]!=' ': r.append((s[i.cluster],T(p,(x+q.x_offset)*k,q.y_offset*k,k)))
        x+=q.x_advance
    return r
def word(n,s,size=1000,close=0,flick=None):
    """Write a word; pull what follows the apostrophe back by `close` and draw the apostrophe as a pen flick."""
    r=write(n,s,size);out=[];sh=0
    for c,p in r:
        if c=='’':
            b=p.bounds;sh=-close
            if flick:
                x=(b[0]+b[2])/2-close/2+flick.get('dx',0);y=b[3]+flick.get('dy',0);h=flick['h'];w=flick['w']
                p=topath(sweep(bez([(x+h*.20,y),(x+h*.22,y-h*.35),(x+h*.08,y-h*.7),(x-h*.22,y-h)]),w,w*.45,50,(.0,.8)))
            else: p=T(p,-close/2)
        else: p=T(p,sh)
        out.append(p)
    return out
def stroke(c,nib,thin,ang=35,taper=(.1,.3)): return topath(sweep(bez(*c,n=90),nib,thin,ang,taper))
def ob(p): return p[-1].bounds
def fin(ps,rot): return [(T(U(*ps),rot=rot),0)]
def s1(): # classic pen
    a=word('mrs-saint-delafield','Ahmad');b=word('mrs-saint-delafield','Alzu’bi',close=150,flick=dict(h=190,w=38,dy=30));dx=ob(a)[2]-b[0].bounds[0]-150
    b=[T(p,dx) for p in b];e=ob(b);x,y=max((q for _,v in b[-1].segments for q in v if q),key=lambda q:q[0]);x-=24;y-=8   # where the pen leaves the i
    f=stroke([[(x,y),(x+85,y+88),(x+300,y+125),(x+180,y-80)],[(x-50,y-390),(x-1200,y-330),(x-2050,y-300)]],28,14,40,(.0,.45))
    return fin(a+b+[f],5)
def s2(): # everyday hand
    n='nothing-you-could-do';a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=20,flick=dict(h=210,w=52,dy=40));dx=ob(a)[2]-b[0].bounds[0]-40;b=[T(p,dx) for p in b];e=ob(b)
    f=stroke([[(dx-420,-250),(dx+300,-190),(dx+900,-175),(e[2]+160,-120)]],40,24,30,(.03,.5))
    return fin(a+b+[f],4)
def s3(): # copperplate at speed
    n='herr-von-muellerhoff';a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=165,flick=dict(h=190,w=36,dy=20));dx=ob(a)[2]-b[0].bounds[0]-190;b=[T(p,dx) for p in b]
    return fin(a+b,3)
def s4(): # brush
    n='mr-dafoe';a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=60);dx=ob(a)[2]-b[0].bounds[0]-120;b=[T(p,dx) for p in b];e=ob(b)
    f=stroke([[(120,-265),(900,-150),(1700,-120),(e[2]+40,-190)]],78,30,75,(.02,.75))
    return fin(a+b+[f],5)
def s5(): # stacked, airy
    n='windsong';a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=20,flick=dict(h=200,w=40,dy=60));return fin(a+[T(p,520,-760) for p in b],4)
def s6(): # fast marker, underlined with a Z
    n='kristi';a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=60);dx=ob(a)[2]-b[0].bounds[0]-20;b=[T(p,dx) for p in b];e=ob(b);x=e[2]
    f=stroke([[(300,-150),(800,-110),(1200,-90),(x+30,-70)],[(x-200,-150),(x-600,-250),(x-820,-330)],[(x-500,-310),(x-250,-290),(x+150,-250)]],34,17,55,(.02,.35))
    return fin(a+b+[f],5)
def mon(n,ov,sc=1.0,dy=0,rot=4,z='z'):
    a=write(n,'A')[0][1];q=T(write(n,z)[0][1],0,0,sc);return fin([a,T(q,a.bounds[2]-q.bounds[0]-ov,dy)],rot)
M={1:('mrs-saint-delafield',215),2:('nothing-you-could-do',60),3:('herr-von-muellerhoff',235),4:('mr-dafoe',150),5:('windsong',230),6:('kristi',30)}
def sig(n): return [s1,s2,s3,s4,s5,s6][n-1]()
def mono(n): return mon(*M[n])
