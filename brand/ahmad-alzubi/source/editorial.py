"""Concept 4: Bodoni Moda (SIL OFL), re-spaced and outlined."""
import io,os
from geom import *
from fontTools.ttLib import TTFont
F=os.environ.get('FONTS','/tmp/claude-0/s/169535855503/scratchpad/fonts')
def font(n,w=400,st='normal',sub='latin'): return TTFont(f'{F}/{n}/package/files/{n}-{sub}-{w}-{st}.woff2')
def glyph(f,ch,cap=700):
    gs=f.getGlyphSet();p=P();q=P();gs[f.getBestCmap()[ord(ch)]].draw(p.getPen(glyphSet=gs))
    b=P();gs[f.getBestCmap()[ord('H')]].draw(b.getPen(glyphSet=gs));p.simplify(fix_winding=True)
    return T(p,s=cap/b.bounds[3])
def text(f,s,gap,cap=700,kern={},space=260):
    x=0;out=[];prev=''
    for c in s:
        if c==' ': x+=space;prev='';continue
        g=glyph(f,c,cap);b=g.bounds;x+=kern.get(prev+c,0) if prev else 0
        out.append(T(g,x-b[0],0));x+=b[2]-b[0]+gap;prev=c
    return out
def editorial():
    f=font('bodoni-moda')
    A=glyph(f,'A',1540);b=A.bounds;A=T(A,-b[0],0)
    x=b[2]-b[0]
    top=text(f,'HMAD',26);bot=text(f,'LZU’B',26,kern={'U’':10,'’B':10,'LZ':-6})
    i=glyph(f,'I');last=bot[-1].bounds[2];bot.append(T(i,last+26-i.bounds[0],0))
    ox=lambda y:x-430*0
    k=.5*0
    # the A's right flank leans away, so the upper line tucks in closer than the lower
    W=bot[-1].bounds[2]+340;gp=(W-top[-1].bounds[2])/3;top=[T(p,gp*n) for n,p in enumerate(top)]
    return A,U(*[T(p,x-300,840) for p in top]),U(*[T(p,x+40,0) for p in bot])

def arabic(size=700):
    """al-Zu'bi in Arabic, shaped with HarfBuzz; returns (all but ayn, ayn)."""
    import uharfbuzz as hb
    f=font('amiri',sub='arabic');f.flavor=None;b=io.BytesIO();f.save(b);h=hb.Font(hb.Face(b.getvalue()));u=hb.Buffer();s='الزعبي';u.add_str(s);u.guess_segment_properties();hb.shape(h,u)
    gs=f.getGlyphSet();od=f.getGlyphOrder();x=0;I=[];Y=[]
    for i,q in zip(u.glyph_infos,u.glyph_positions):
        p=P();gs[od[i.codepoint]].draw(p.getPen(glyphSet=gs))
        if len(list(p.segments)): (Y if s[i.cluster]=='ع' else I).append(T(p,x+q.x_offset,q.y_offset))
        x+=q.x_advance
    return U(*I),U(*Y)
