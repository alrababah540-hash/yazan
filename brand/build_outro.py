"""Signature outro: "Think with" fades in, then the signature is written along real pen paths.
Usage: python3 build_outro.py   (needs ffmpeg, numpy, scipy, cairosvg, fonttools, uharfbuzz, skia-pathops)"""
import io, json, subprocess, sys
import numpy as np, cairosvg, uharfbuzz as hb
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, median_filter
from scipy.spatial import cKDTree
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import build_signature as B

P = json.load(open('palette.json')); FONT = 'font_files/Whisper-Regular.ttf'
W, H, FPS, SS, SIG_W = 1080, 1920, 30, 3, 780
T_TAG, T_WRITE, D_WRITE, T_END = (.25, .75), .75, 2.5, 4.8
# Pen strokes per letter in font units, in the order a hand would write them
PEN = {
 'S': [[(755,485),(778,540),(765,590),(700,607),(600,597),(500,556),(400,487),(320,418),(290,370),(310,330),(380,303),(500,283),(600,258),(630,210),(618,150),(560,85),(480,30),(380,-30),(250,-90),(130,-125),(60,-135),(15,-115),(30,-80),(100,-35),(200,5),(320,35),(450,62),(560,80),(625,82)]],
 'a': [[(345,282),(300,290),(250,272),(170,215),(90,135),(45,70),(38,30),(60,22),(110,50),(200,120),(290,205),(345,258)],[(415,298),(370,245),(330,180),(300,110),(290,20)]],
 'e': [[(95,148),(130,143),(175,148),(230,180),(275,235),(287,272),(255,288),(200,272),(140,215),(80,140),(35,80),(22,45),(45,13),(90,5),(160,25),(220,60),(258,86)]],
 'd': [[(330,262),(290,272),(230,252),(150,195),(70,110),(25,45),(28,20),(60,25),(130,75),(220,150),(300,228)],[(518,500),(480,455),(420,365),(350,255),(310,170),(278,80),(272,20),(302,0)]],
 'H': [[(668,290),(610,282),(570,305),(565,350),(600,410),(670,460),(740,500),(795,558),(785,515),(740,440),(640,290),(540,180),(430,70),(320,-20),(220,-90),(120,-135),(60,-110),(28,-40),(25,50),(50,130),(112,207)],[(1283,627),(1210,590),(1120,480),(1020,350),(920,225),(850,110),(810,40),(795,0),(830,10),(900,48)],[(345,243),(300,215),(232,180),(330,212),(500,232),(700,242),(850,238),(1003,230)]],
 'i': [[(190,250),(145,200),(95,120),(40,45),(5,8),(60,42),(140,80),(242,108)]],
 '.': [[(238,436),(208,394)]],
 'n': [[(175,238),(115,180),(65,100),(15,18),(70,80),(150,145),(230,205),(295,238),(330,235),(305,180),(280,110),(275,60),(300,42),(350,52),(400,78),(427,99)]],
 'w': [[(165,278),(120,220),(70,140),(20,70),(35,45),(80,60),(150,125),(230,205),(290,285),(318,310),(280,250),(250,170),(235,90),(250,45),(300,38),(370,80),(440,160),(475,220),(450,262),(485,245),(546,247)]],
}
def curve(pts, step=6):                      # centripetal-ish Catmull-Rom, resampled evenly
    p=np.array([pts[0]]+list(pts)+[pts[-1]],float); out=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        t=np.linspace(0,1,24,endpoint=False)[:,None]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    q=np.vstack(out+[p[-1:]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    u=np.arange(0,s[-1],step); return np.c_[np.interp(u,s,q[:,0]),np.interp(u,s,q[:,1])],s[-1]

d,bb=B.build(FONT); uw=bb[2]-bb[0]; k=SIG_W*SS/uw; pad=60*SS
cw=int(SIG_W*SS+2*pad)//SS*SS; ch=int((bb[3]-bb[1])*k+2*pad)//SS*SS
def raster(paths):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}">{paths}</svg>'
    return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode()))))[...,3]/255.
X=lambda x:(x-bb[0])*k+pad; Y=lambda y:(y-bb[1])*k+pad       # y already flipped (down)

def glyphs(text='Saeed Hinnawi',space=.55):
    f=TTFont(FONT);gs=f.getGlyphSet();o=f.getGlyphOrder()
    font=hb.Font(hb.Face(open(FONT,'rb').read()));b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(font,b,{});x=0
    for i,q in zip(b.glyph_infos,b.glyph_positions):
        c=text[i.cluster]
        if c!=' ':
            pen=SVGPathPen(gs);gs[o[i.codepoint]].draw(pen);yield c,x+q.x_offset,pen.getCommands()
        x+=q.x_advance*(space if c==' ' else 1)
def build_time():
    items=[];dots=[]
    for c,gx,cmd in glyphs():
        a=raster(f'<g transform="translate({X(gx)} {Y(0)}) scale({k} {-k})"><path d="{cmd}"/></g>')
        if c=='i':
            row=int(Y(-330)); top=a.copy();top[row:]=0;a[:row]=0; dots.append(('.',gx,top))
        items.append((c,gx,a))
    clock=0;res=[]
    for c,gx,a in items+dots:
        tm=np.full(a.shape,np.inf);yy,xx=np.nonzero(a>0);pix=np.c_[xx,yy];best=np.full(len(pix),np.inf);near=np.full(len(pix),np.inf);nt=np.zeros(len(pix))
        r=edt(a>.5)
        for st in PEN[c]:
            q,L=curve(st);pts=np.c_[X(gx+q[:,0]),Y(-q[:,1])];dur=L**.8;u=np.linspace(0,1,len(pts));u=.65*u+.35*(3*u**2-2*u**3)
            # median keeps the radius from ballooning where strokes cross
            rad=median_filter(r[np.clip(pts[:,1].astype(int),0,ch-1),np.clip(pts[:,0].astype(int),0,cw-1)],41,mode='nearest')*1.12+2
            t=clock+u*dur
            for j in range(len(pts)):
                h=np.hypot(pix[:,0]-pts[j,0],pix[:,1]-pts[j,1]);m=(h<=rad[j])&(best==np.inf);best[m]=t[j]
                m=h<near;near[m]=h[m];nt[m]=t[j]
            clock+=dur+(35 if c!='.' else 50)
        best=np.where(np.isinf(best),nt,best);tm[yy,xx]=best;res.append((a,tm))
    return res,clock
G,TOTAL=build_time()
ease=lambda x:1-(1-np.clip(x,0,1))**3
tag,tb=B.build('font_files/Marcellus-Regular.ttf','Think with',1)
s=uw*.172/(tb[2]-tb[0]);tx=bb[0]+uw*.182-tb[0]*s;ty=bb[1]+uw*.018
TAG=raster(f'<g transform="translate({X(tx)} {Y(ty)}) scale({s*k})"><path d="{tag}"/></g>')
down=lambda m:m.reshape(ch//SS,SS,cw//SS,SS).mean((1,3))
def alpha(t):
    now=np.interp(t,[T_WRITE,T_WRITE+D_WRITE],[0,TOTAL]);m=np.zeros((ch,cw))
    if t>T_WRITE:
        for a,tm in G: np.maximum(m,a*np.clip((now-tm)/9,0,1),out=m)
        if t>=T_WRITE+D_WRITE+.1: m=np.maximum.reduce([a for a,_ in G])
    e=ease((t-T_TAG[0])/(T_TAG[1]-T_TAG[0]));dy=int(round((1-e)*14*SS))
    return np.maximum(down(m),down(np.roll(TAG,dy,0))*e)
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
ox,oy=(W-cw//SS)//2,(H-ch//SS)//2-40
def full(t):
    A=np.zeros((H,W));A[oy:oy+ch//SS,ox:ox+cw//SS]=alpha(t);return A
def enc(name,pix,args):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt',pix,'-s',f'{W}x{H}','-r',str(FPS),'-i','-',*args,name],stdin=subprocess.PIPE)
if __name__=='__main__':
    X264=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','14','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']
    jobs=[('dark_green',P['dark_green'],P['beige']),('beige',P['beige'],P['deep_green']),('deep_green',P['deep_green'],P['beige']),('black_for_screen_blend','#000000',P['beige'])]
    pr=[(enc(f'video/outro_{n}.mp4','rgb24',X264),rgb(bg),rgb(fg)) for n,bg,fg in jobs]
    mov=enc('video/outro_transparent.mov','rgba',['-vf','scale=out_color_matrix=bt709','-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le','-qscale:v','9','-vendor','apl0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709'])
    fg=rgb(P['beige'])
    for i in range(int(T_END*FPS)):
        A=full(i/FPS)[...,None]
        for q,b,f in pr: q.stdin.write((b+(f-b)*A).round().astype(np.uint8).tobytes())
        mov.stdin.write(np.dstack([np.broadcast_to(fg,(H,W,3)),A*255]).round().astype(np.uint8).tobytes())
    for q in [x[0] for x in pr]+[mov]: q.stdin.close();assert q.wait()==0
