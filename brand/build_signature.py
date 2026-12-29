# Builds the vector signature (Whisper, OFL). Needs: fonttools uharfbuzz skia-pathops
import json
import uharfbuzz as hb, pathops
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
def build(ttf,text='Saeed Hinnawi',space=0.55):
    f=TTFont(ttf);gs=f.getGlyphSet();o=f.getGlyphOrder()
    font=hb.Font(hb.Face(open(ttf,'rb').read()));b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(font,b,{})
    p=pathops.Path();x=0
    for i,q in zip(b.glyph_infos,b.glyph_positions):
        g=o[i.codepoint];gs[g].draw(TransformPen(p.getPen(glyphSet=gs),(1,0,0,-1,x+q.x_offset,-q.y_offset)))
        x+=q.x_advance*(space if text[i.cluster]==' ' else 1)
    p.simplify(fix_winding=True,keep_starting_points=False)
    s=SVGPathPen(None,lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'));p.draw(s);return s.getCommands(),p.bounds
def svg(d,b,c,pad=.04):
    w,h=b[2]-b[0],b[3]-b[1];m=w*pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]-m:.0f} {b[1]-m:.0f} {w+2*m:.0f} {h+2*m:.0f}" role="img" aria-label="Saeed Hinnawi"><path fill="{c}" d="{d}"/></svg>'
if __name__=='__main__':
    P=json.load(open('palette.json'));T='font_files/Whisper-Regular.ttf'
    for t,n in (('Saeed Hinnawi','signature'),('S','initial')):
        d,b=build(T,t)
        for k in ('olive','ivory','terracotta'): open(f'signature/{n}_{k}.svg','w').write(svg(d,b,P[k]).replace('Saeed Hinnawi',t))
    # Full signature: tiny "Think with" tucked between the S and the d
    d,b=build(T);t,tb=build('font_files/Marcellus-Regular.ttf','Think with',1)
    w=b[2]-b[0];s=w*.172/(tb[2]-tb[0]);x=b[0]+w*.182-tb[0]*s;y=b[1]+w*.018
    top=min(b[1],y+tb[1]*s);m=w*.04
    for k in ('olive','ivory','terracotta'):
        open(f'signature/think_with_{k}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]-m:.0f} {top-m:.0f} {w+2*m:.0f} {b[3]-top+2*m:.0f}" role="img" aria-label="Think with Saeed Hinnawi" fill="{P[k]}"><path d="{d}"/><path transform="translate({x:.1f} {y:.1f}) scale({s:.5f})" d="{t}"/></svg>')
