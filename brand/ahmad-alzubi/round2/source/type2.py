"""Glyph access for the open-licence typefaces that concepts 2, 4, 5 and 6 start from."""
import os
from geom import *
from fontTools.ttLib import TTFont
from functools import lru_cache
F=os.environ.get('FONTS','/tmp/claude-0/s/169535855503/scratchpad/fonts')
@lru_cache(None)
def font(n,w): return TTFont(f'{F}/{n}/package/files/{n}-latin-{w}.woff2')
def glyph(f,ch,cap=700):
    gs=f.getGlyphSet();n=f.getBestCmap()[ord(ch)];p=P();gs[n].draw(p.getPen(glyphSet=gs));b=P();gs[f.getBestCmap()[ord('H')]].draw(b.getPen(glyphSet=gs));p.simplify(fix_winding=True);k=cap/b.bounds[3]
    return T(p,s=k),gs[n].width*k
def setx(f,s,track=0,cap=700,kern={},sub={}):
    """Set text on font advances. Returns [(char, path)]."""
    x=0;out=[];pv=''
    for c in s:
        x+=kern.get(pv+c,0);g,w=glyph(f,sub.get(c,c) if sub.get(c,c) else c,cap)
        if c!=' ': out.append((c,T(g,x,0)))
        x+=w+track;pv=c
    return out
