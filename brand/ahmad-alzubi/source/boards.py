import json,sys,os,html
from concepts import *
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
INK,BONE,CH,CHD='#0F1115','#F3F1EC','#C7A76C','#9A7430'
F="font-family:'Hanken Grotesk',Helvetica,Arial,sans-serif;"
def board(name,title,h,body,bg='#FFFFFF',col=INK,fonts=''):
    s=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600{fonts}&display=swap">
<style>
body{{margin:0}}
a{{color:#0F1115}}a:hover{{color:#9A7430}}
</style>
</helmet>
<div style="width:1600px;height:{h}px;box-sizing:border-box;background:{bg};color:{col};{F}font-size:22px;line-height:1.45;display:flex;flex-direction:column;overflow:hidden">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1600,"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>'''
    open(f'{OUT}/{name}.dc.html','w').write(s);BOARDS.append((name,title,h))
BOARDS=[]
def cell(c,bg,flex='1 1 0',extra=''): return f'<div style="flex:{flex};min-width:0;background:{bg};display:flex;align-items:center;justify-content:center;{extra}">{c}</div>'
def rowd(cs,h): return f'<div style="display:flex;height:{h}px;flex:none">{"".join(cs)}</div>'
H1='margin:0;font-size:52px;line-height:1.08;font-weight:500;letter-spacing:-0.01em'
P='margin:0;text-wrap:pretty;'
# ---- cover
ar_i,ar_y=arabic()
board('Main','The idea',1000,rowd([
 cell(svg(sym(6),(BONE,CH),w=640),INK,'0 0 860px'),
 f'<div style="flex:1;min-width:0;background:{BONE};box-sizing:border-box;padding:72px;display:flex;flex-direction:column;justify-content:space-between;gap:32px"><div style="display:flex;flex-direction:column;gap:24px"><h1 style="{H1}">The smallest mark in Alzu’bi is a whole letter.</h1><p style="{P}font-size:26px">In Arabic the apostrophe is <em>ayn</em>, a full consonant that Latin type shrinks to a tick and many forms drop. The part most easily lost is the part worth building on.</p></div><div style="display:flex;justify-content:center">{svg([(ar_i,0),(ar_y,1)],(INK,CHD),w=430,label="Alzu’bi written in Arabic, with the letter ayn highlighted")}</div><p style="{P}">Five directions follow, each built on a different belief about what a personal mark should be. Then a verdict, a refinement and the finished identity.</p></div>'],1000))
# ---- concepts
def concept(n,name,title,line,prw,prh,c,rat,spec,fonts='',symw=300):
    """c: ground, main, accent, small ; alt ground, main, accent, small"""
    g,m,a,t,g2,m2,a2,t2=c
    sz=lambda f:dict(w=prw*f)
    head=f'<div style="height:150px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:64px;background:#FFFFFF"><h1 style="{H1}">{title}</h1><p style="{P}font-size:24px;max-width:760px">{line}</p></div>'
    k=min(1,430/prw,200/(prw*(bnd(prim(n))[3]-bnd(prim(n))[1])/(bnd(prim(n))[2]-bnd(prim(n))[0])))
    small=lambda bg,col,x='':cell(svg(prim(n),col,**sz(k)),bg,extra=x)
    body=head+rowd([cell(svg(prim(n),(m,a,t),w=prw),g,'0 0 1070px'),cell(svg(sym(n),(m2,a2),w=symw,label="Standalone symbol"),g2)],680)+rowd([small('#FFFFFF',('#000000',)*3,'box-sizing:border-box;border-bottom:1px solid #D9D9D9;'),small('#000000',('#FFFFFF',)*3),small(g2,(m2,a2,t2))],300)
    body+=f'<div style="flex:1;display:flex;gap:64px;padding:48px 64px;box-sizing:border-box;background:#FFFFFF"><div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:14px"><h2 style="margin:0;font-size:26px;font-weight:600">Why it works</h2><p style="{P}">{rat}</p></div><div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:14px"><h2 style="margin:0;font-size:26px;font-weight:600">Typography</h2>{spec}</div></div>'
    board(name,title,1420,body,fonts=fonts)
sp=lambda fam,s,t,sz=44:f'<p style="margin:0;font-family:{fam};font-size:{sz}px;line-height:1.2">{s}</p><p style="{P}">{t}</p>'
concept(1,'Concept1','Shared stroke','Monogram. Two letters should need each other.',560,0,(INK,CH,CH,BONE,BONE,INK,INK,INK),
 'Z and A both contain the same rising diagonal, so the mark draws it once. The top bar of the Z runs into the peak of the A. The crossbar of the A runs out to become the base of the Z. Take either letter away and the other collapses.',
 sp("Italiana,Didot,serif",'AHMAD ALZU’BI','Italiana, opened wide. Its thin, even strokes stay quiet beside a mark that carries the contrast.'),'&family=Italiana',360)
concept(2,'Concept2','The missing crossbar','Wordmark. The name is the logo, and its punctuation does the work.',860,0,('#3E0F1B','#F2E6DC','#E3A85B','#F2E6DC','#F2E6DC','#3E0F1B','#A8621B','#3E0F1B'),
 'The three As give up their crossbars. In place of each sits the exact apostrophe from Alzu’bi, same shape and same size. One small wedge appears four times and gives the name a rhythm that no typeface can supply.',
 svg([(U(*[T(p,i*900) for i,p in enumerate((U(*A()),M(),Z(),B()))]),0)],(INK,),h=62,label='Custom letters A, M, Z, B')+f'<p style="{P}">Drawn from scratch: a flared sans, waisted at mid-height like letters cut in stone. No font behind it.</p>','',300)
concept(3,'Concept3','One mass, one cut','Symbol. Remove material until a name appears.',430,0,('#2A2D31','#C9CDD2','#C9CDD2','#C9CDD2','#C9CDD2','#2A2D31','#2A2D31','#2A2D31'),
 'The A is a solid. A single Z-shaped incision divides it into two interlocking pieces, one for each name. The cut runs parallel to the A’s own edge, so nothing is added. The Z exists only where metal has been taken away.',
 sp("Jost,Futura,sans-serif",'AHMAD ALZU’BI','Jost Medium, a geometric sans in the Futura line. Its plain, even strokes let the solid do the talking.',42),'&family=Jost:wght@500',340)
concept(4,'Concept4','One initial, two names','Editorial. Composition is the identity.',780,0,('#F4EFE3','#0D0D0D','#0D0D0D','#0D0D0D','#0D0D0D','#F4EFE3','#F4EFE3','#F4EFE3'),
 'Both names begin with A, so a single drop capital opens both lines, the way a magazine opens a feature. The symbol keeps the layout and removes the words: one initial and two baselines waiting to be read.',
 sp("'Bodoni Moda',Didot,serif",'AHMAD ALZU’BI','Bodoni Moda, set tight enough for the serifs to nearly touch, with both lines justified to one edge.'),'&family=Bodoni+Moda:opsz,wght@6..96,400',330)
concept(5,'Concept5','The signing line','Signature. A gesture, reduced until it can be repeated.',860,0,('#101F3C','#DADDE2','#DADDE2','#DADDE2','#DADDE2','#101F3C','#101F3C','#101F3C'),
 'Three movements: the A, then one long stroke, then the apostrophe. The middle stroke does three jobs. It crosses the A, turns to form the Z, then runs on as the line a person signs above, where the full name sits.',
 sp("'Hanken Grotesk',sans-serif",'<span style="letter-spacing:.2em">AHMAD ALZU’BI</span>','Hanken Grotesk, small and wide, as a printed name beneath a signature. The gesture itself is drawn with a simulated broad nib.',34),'',380)
# ---- evaluation
W={1:('Unmistakable, and only possible with these two letters.','Hairlines vanish when small. Even weight lets the Z read as a 7.','Selected'),
2:('The best use of the apostrophe. Reads instantly.','Needs width. Alone, the symbol is only an A, and the wedge can look like a claw.','Idea carried forward'),
3:('Strongest silhouette, and the toughest in one colour.','A triangle recalls warning signs and many companies. More corporation than person.','Set aside'),
4:('The most beautiful on a page.','Readers may see HMAD and LZU’BI. A name cannot risk that.','Set aside'),
5:('Warm and human. Ideal on a letter or artwork.','The least authoritative, and the first to break down on a phone.','Set aside')}
rows=''
for n in range(1,6):
    w=W[n];it=sym(n);b=bnd(it);r=(b[2]-b[0])/(b[3]-b[1])
    f=lambda s:svg(it,(INK,INK),h=s if r<1.5 else s*1.5/r,label=f'Symbol at {s} pixels')
    hi=n==1
    rows+=f'<div style="display:grid;grid-template-columns:270px 210px minmax(0,1fr) minmax(0,1fr) 190px;column-gap:36px;align-items:center;height:172px;padding:0 64px;box-sizing:border-box;background:{INK if hi else "transparent"};color:{BONE if hi else INK};border-top:1px solid #CFCBC2"><h2 style="margin:0;font-size:26px;line-height:1.2;font-weight:600">{["","Shared stroke","The missing crossbar","One mass, one cut","One initial, two names","The signing line"][n]}</h2><div style="display:flex;align-items:center;gap:22px">{(f(72)+f(32)+f(16)).replace(INK,BONE if hi else INK)}</div><p style="{P}">{w[0]}</p><p style="{P}">{w[1]}</p><p style="{P}font-weight:600">{w[2]}</p></div>'
board('Verdict','Verdict',1180,f'<div style="padding:64px 64px 40px;display:flex;justify-content:space-between;gap:64px;align-items:flex-end"><h1 style="{H1};flex:0 0 640px">Shared stroke is the one to build on.</h1><p style="{P}font-size:24px">A mark lives longest when it is made of facts about its owner. Only this one needs both initials to stand up. Its two faults are fixable, and the wordmark concept holds one of the fixes.</p></div><div style="display:grid;grid-template-columns:270px 210px minmax(0,1fr) minmax(0,1fr) 190px;column-gap:36px;padding:0 64px 14px;font-size:20px"><span></span><span>At 72, 32 and 16 px</span><span>Strength</span><span>Weakness</span><span>Decision</span></div>{rows}<div style="flex:1"></div>',BONE)
# ---- refinement
def cons():
    it=sym(6);w=820;x0,y0,x1,y1=-160,-90,1060,800;k=w/(x1-x0);m,a=it[0][0],it[1][0]
    ln=lambda a,b,c,e:f'<line x1="{a}" y1="{-b}" x2="{c}" y2="{-e}" stroke="{CHD}" stroke-width="1.6" stroke-dasharray="7 6"/>'
    g=ln(x0,700,x1,700)+ln(x0,0,x1,0)+ln(x0,236,x1,236)+ln(12,-70,356,790)+ln(168,-70,512,790)+ln(786,-70,442,790)
    return f'<svg role="img" aria-label="Construction drawing of the monogram" width="{w}" height="{(y1-y0)*k:.0f}" viewBox="{x0} {-y1} {x1-x0} {y1-y0}" style="display:block;flex:none"><path fill="{INK}" d="{d(m,0)}"/><path fill="{CHD}" d="{d(a,0)}"/>{g}</svg>'
st=lambda h,t,x='':f'<div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:10px">{x}<h2 style="margin:0;font-size:26px;line-height:1.25;font-weight:600">{h}</h2><p style="{P}">{t}</p></div>'
cuts=''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:16px"><div style="height:150px;display:flex;align-items:center">{svg(sym(6,c),(INK,CHD),h=140,label=l)}</div><span style="font-size:20px;text-align:center"><b style="font-weight:600">{l}</b><br>{t}</span></div>' for c,l,t in(('display','Display cut','mark 120 px and taller'),('text','Text cut','mark 40 to 120 px'),('micro','Micro cut','mark under 40 px')))
board('Refinement','Refinement',1500,f'<div style="padding:64px 64px 32px"><h1 style="{H1}">Three changes turned a good monogram into a personal one.</h1></div>'
 +f'<div style="display:flex;height:620px;flex:none;align-items:center;gap:40px;padding:0 64px;box-sizing:border-box"><div style="flex:0 0 420px;display:flex;flex-direction:column;gap:20px;align-items:center">{svg(sym(1),("#77736A",),w=330,label="First version")}<span style="font-size:20px">As first presented</span></div><div style="flex:1;display:flex;justify-content:flex-end">{cons()}</div></div>'
 +f'<div style="display:flex;gap:48px;padding:24px 64px 44px">{st("The weight breaks at the crossbar","The shared stroke is heavy only while it belongs to the Z, then drops to a hairline. A bold Z now stands inside a light A, and the 7 is gone.")}{st("The apostrophe comes home","The wedge from the wordmark concept fills the open corner at the right, balancing the bar at top left. It is the only part ever set in colour.")}{st("Three cuts, one drawing","Hairlines thicken as the mark shrinks, as metal type once did. The silhouette holds from a banner down to a browser tab.")}</div>'
 +f'<div style="flex:1;background:{BONE};display:flex;justify-content:space-around;align-items:center;padding:0 64px">{cuts}</div>')
# ---- final
sw=lambda c,n,h,t:f'<div style="flex:1;background:{c};color:{t};padding:28px 32px;display:flex;flex-direction:column;justify-content:flex-end;box-sizing:border-box"><b style="font-weight:600">{n}</b><span>{h}</span></div>'
seq,gp=serif_word();idx=[0,1,2,4,6,7,8,9,10,11];gl=lambda i:f'<div style="display:flex;align-items:center;justify-content:center;height:128px;border:1px solid #DAD6CC;box-sizing:border-box">{svg([(U(seq[i],rect(0,-8,.1,-7.9),rect(0,712,.1,712.1)),1 if i==9 else 0)],(INK,CHD),h=74,label="Custom character")}</div>'
board('Final','Final identity',1980,
 rowd([cell(svg(prim(6),(BONE,CH),w=760),INK)],820)
 +rowd([cell(svg(prim(7),(INK,CHD),w=560),BONE),cell(svg(prim(8),(INK,CHD),w=640),'#FFFFFF')],320)
 +rowd([cell(svg(prim(7),('#000000',)*2,w=440),'#FFFFFF',extra='box-sizing:border-box;border-top:1px solid #DAD6CC;border-bottom:1px solid #DAD6CC;'),cell(svg(prim(7),('#FFFFFF',)*2,w=440),'#000000')],260)
 +f'<div style="display:flex;gap:64px;padding:48px 64px;height:380px;flex:none;box-sizing:border-box;align-items:center"><div style="flex:0 0 900px;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px">{"".join(map(gl,idx))}</div><div style="flex:1;display:flex;flex-direction:column;gap:14px"><h1 style="{H1};font-size:40px">Lettering cut to match the mark</h1><p style="{P}">Ten characters drawn for this name alone. The Z is the Z of the monogram, the L borrows its upturned terminal, and stems and hairlines keep the same high contrast.</p></div></div>'
 +f'<div style="display:flex;flex:1">{sw(INK,"Ink",INK,BONE)}{sw(BONE,"Bone",BONE,INK)}{sw(CH,"Champagne, on dark",CH,INK)}{sw(CHD,"Bronze, on light",CHD,"#FFFFFF")}</div>')
# ---- in use
cap=lambda t:f'<p style="margin:0;font-size:20px;line-height:1.3">{t}</p>'
fig=lambda c,t,w:f'<div style="flex:0 0 {w}px;display:flex;flex-direction:column;gap:14px">{c}{cap(t)}</div>'
sh='box-shadow:0 1px 2px rgba(0,0,0,.10),0 14px 34px rgba(0,0,0,.10);'
av=lambda s,cut,k=.60:f'<div style="width:{s}px;height:{s}px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;flex:none">{svg(sym(6,cut),(BONE,CH),w=s*k)}</div>'
cardF=f'<div style="height:253px;background:{INK};display:flex;align-items:center;justify-content:center;{sh}">{svg(sym(6),(BONE,CH),w=150)}</div>'
cardB=f'<div style="height:253px;background:#FFFFFF;box-sizing:border-box;padding:34px;display:flex;flex-direction:column;justify-content:space-between;{sh}">{svg(prim(9),(INK,CHD),w=270)}<div style="font-size:16px;line-height:1.5">[YOUR TITLE]<br>[PHONE]<br>[EMAIL]</div></div>'
doc=f'<div style="height:520px;background:#FFFFFF;box-sizing:border-box;padding:40px;display:flex;flex-direction:column;justify-content:space-between;{sh}"><div style="display:flex;justify-content:space-between;align-items:flex-start">{svg(sym(6,"text"),(INK,CHD),w=74)}<span style="font-size:15px">[DATE]</span></div>{svg(prim(9),(INK,CHD),w=190)}</div>'
web=f'<div style="height:520px;background:{BONE};{sh}display:flex;flex-direction:column"><div style="height:76px;background:#FFFFFF;display:flex;align-items:center;justify-content:space-between;padding:0 36px;font-size:17px">{svg(prim(9),(INK,CHD),w=250)}<div style="display:flex;gap:30px"><span>Work</span><span>About</span><span>Contact</span></div></div><div style="flex:1;display:flex;align-items:center;justify-content:flex-end;overflow:hidden;background:{INK};position:relative">{svg(sym(6),(BONE,CH),w=530,style="position:absolute;right:64px;top:30px;")}</div></div>'
ban=f'<div style="height:300px;background:{BONE};display:flex;align-items:center;justify-content:center;{sh}">{svg(prim(7),(INK,CHD),w=560)}</div>'
vid=f'<div style="height:300px;position:relative;overflow:hidden;background:linear-gradient(#2B4A63,#D9A27A)"><svg aria-hidden="true" width="533" height="300" viewBox="0 0 533 300" style="position:absolute;left:0;top:0"><path fill="#A8694A" d="M0 190C120 150 210 215 330 180S480 150 533 168V300H0Z"/><path fill="#5E3328" d="M0 250C140 200 260 262 380 226S500 214 533 222V300H0Z"/></svg><div style="position:absolute;right:24px;bottom:22px;opacity:.9">{svg(sym(6,"text"),("#FFFFFF","#FFFFFF"),w=68)}</div></div>'
prof=f'<div style="height:253px;display:flex;align-items:center;gap:32px">{av(250,"display",.62)}<div style="display:flex;flex-direction:column;gap:20px;align-items:center">{av(88,"text")}{av(40,"micro",.66)}</div><div style="display:flex;flex-direction:column;gap:20px;align-items:center">{svg(sym(6,"micro"),(INK,CHD),h=32)}{svg(sym(6,"micro"),(INK,CHD),h=16)}</div></div>'
pad='display:flex;gap:36px;padding:0 64px;'
board('InUse','In use',1500,f'<div style="padding:56px 64px 36px"><h1 style="{H1}">It holds everywhere the name has to go.</h1></div><div style="{pad}">{fig(prof,"Instagram avatar, comment and favicon sizes",500)}{fig(cardF,"Business card, front",450)}{fig(cardB,"Business card, back",450)}</div><div style="{pad}padding-top:40px">{fig(web,"Website",1064)}{fig(doc,"Official documents",372)}</div><div style="{pad}padding-top:40px">{fig(ban,"Social banner",903)}{fig(vid,"Video watermark, one colour",533)}</div>','#E4E2DD')
pos={'Main':(0,0)};x=0
for n in range(1,6): pos[f'Concept{n}']=((n-1)*1680,1460)
for i,n in enumerate(('Verdict','Refinement','Final','InUse')): pos[n]=(i*1680,3400)
idx=dict(v=3,createdOnFiles=dict(v=1,at='2026-12-22T15:00:00Z'),title="Ahmad Alzu'bi identity",launch=dict(view='canvas'),pages=[],boards={f'{n}.dc.html':dict(x=pos[n][0],y=pos[n][1],w=1600,h=h,title=t) for n,t,h in BOARDS},order=[f'{n}.dc.html' for n,_,_ in BOARDS],
 notes=dict(t1=dict(x=0,y=1160,text='Five directions',kind='title1',maxW=8320),t2=dict(x=0,y=3100,text='Verdict, refinement and final identity',kind='title1',maxW=6640)),designSystems=[])
json.dump(idx,open(f'{OUT}/canvas.json','w'),indent=1,ensure_ascii=False)
