import json,sys,os
from marks2 import *
from comp import svg as _svg,bnd
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);INK='#141414'
from functools import lru_cache
FU=lru_cache(None)(full);FS=lru_cache(None)(full_small);MK=lru_cache(None)(mark);SM=lru_cache(None)(small)
def fit(it,cols,W,H,label="Ahmad Alzu'bi",**k):
    b=bnd(it);r=(b[2]-b[0])/(b[3]-b[1]);return _svg(it,cols,w=min(W,H*r),label=label,**k)
P='margin:0;text-wrap:pretty;'
BO=[]
def board(name,title,h,body,bg='#FFFFFF'):
    open(f'{OUT}/{name}.dc.html','w').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&display=swap">
<style>
body{{margin:0}}
a{{color:#141414}}a:hover{{color:#555555}}
</style>
</helmet>
<div style="width:1600px;height:{h}px;box-sizing:border-box;background:{bg};color:{INK};font-family:'Instrument Sans',Helvetica,Arial,sans-serif;font-size:22px;line-height:1.45;display:flex;flex-direction:column;overflow:hidden">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1600,"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>''');BO.append((name,title,h))
cell=lambda c,bg,w,x='':f'<div style="flex:0 0 {w}px;box-sizing:border-box;background:{bg};display:flex;align-items:center;justify-content:center;{x}">{c}</div>'
rowd=lambda cs,h:f'<div style="display:flex;height:{h}px;flex:none">{"".join(cs)}</div>'
# name, title, language, primary box, dark(bg,main,accent,overlap), light(...), swatches, idea, typography, sample
C={
1:('Arcade','High-end hospitality, and the arcades of Arab cities',(1100,330),('#A9472A','#F0DFC4','#F0DFC4'),('#F0DFC4','#A9472A','#4A1A0E'),[('Terracotta','#A9472A'),('Sand','#F0DFC4'),('Kiln','#4A1A0E')],
 'One arch builds the name. It stands up as A, doubles as M, turns over as U and holds up the crossbar of H. Read together, the letters make a colonnade. The monogram is a doorway: the A is the arch, and the Z is the threshold you step over.',
 'Custom condensed capitals, drawn nearly three times as tall as they are wide, in one even weight.'),
2:('Two points','Swiss modernism',(900,470),('#1438C8','#FFFFFF','#FFFFFF'),('#FFFFFF','#1438C8','#1438C8'),[('Cobalt','#1438C8'),('White','#FFFFFF')],
 'Alzu’bi has two small marks, the apostrophe and the dot of the i. Here they become one identical square, set at one height. In the monogram the same two squares grow to the size of the initials and turn A and Z into a chessboard.',
 'Inter Tight Semibold in upper and lower case, with the apostrophe and the i redrawn on a square module.'),
3:('Plumb line','International architecture studio',(1120,440),('#0B1B33','#CBE5F4','#7DB9DB'),('#DCECF5','#0B1B33','#2E7BA6'),[('Deep navy','#0B1B33'),('Ice blue','#DCECF5'),('Meltwater','#7DB9DB')],
 'An architect’s first line is a vertical. Three stems run far past the word, one up and two down, like plumb lines dropped through a section drawing. The monogram is an elevation: a tall A with the Z braced into its base.',
 'Custom hairline capitals in a single line weight. Crossbars sit low to lengthen the letters.'),
4:('Intaglio','Private investment firm',(900,560),('#12382B','#CBAE6A','#CBAE6A'),('#EFE9D8','#12382B','#12382B'),[('Forest','#12382B'),('Antique gold','#CBAE6A'),('Banknote','#EFE9D8')],
 'Banknotes earn trust with engraved lines that are hard to copy. Thirty-four lines cross this field and never break. The A appears only because each line swells as it passes through. The name is reduced to A. ALZU’BI, as it would be on a brass plate.',
 'Castoro Titling, an inscriptional capital, opened to wide engraver’s spacing.'),
5:('Masthead','Contemporary editorial magazine',(960,520),('#4A0B1D','#F4CDC9','#E4566A','#4A0B1D'),('#F4CDC9','#5A0F24','#DB4A60','#2A0510'),[('Burgundy','#4A0B1D'),('Blush','#F4CDC9'),('Lacquer','#E4566A')],
 'A given name and a family name are two voices, so they get two. AHMAD is upright and loud. Alzu’bi is written across it, like a signature on a cover. Where they overlap, the ink changes. Neither name gives way.',
 'League Gothic against Fraunces Light Italic, cut into each other so the overlap becomes a shape of its own.'),
6:('Eightfold','Exclusive private members’ club',(880,560),('#241537','#CFCCDC','#FFFFFF'),('#E6E3EE','#241537','#7A4FCB'),[('Midnight purple','#241537'),('Silver','#CFCCDC'),('Violet','#7A4FCB')],
 'Eight capital As stand foot to foot and close into an eight-pointed star, a form found across Islamic geometry. Outsiders see an ornament. Members see the initial, because in colour one A is always lit.',
 'Cormorant Upright, an italic drawn without a slant, in upper and lower case. Quiet, courteous, slightly unusual.'),
7:('Catwalk','Luxury fashion house',(1000,500),('#2A1510','#D8966A','#D8966A'),('#F3E5D8','#2A1510','#2A1510'),[('Dark chocolate','#2A1510'),('Copper','#D8966A'),('Powder','#F3E5D8')],
 'Fashion lettering puts its weight in the uprights. This turns the convention on its side: heavy shoes and hats, thread-thin legs. The two lines lock into a block, and the stacked monogram has the poise of a figure walking towards you.',
 'Custom reversed-contrast capitals. Horizontals are seven times the weight of verticals.'),
8:('Monolith','Bold architectural typography',(1000,500),('#2A2D30','#D3D8DC','#D3D8DC'),('#D3D8DC','#232528','#232528'),[('Graphite','#2A2D30'),('Electric silver','#D3D8DC')],
 'Each letter begins as a solid block and loses as little as possible. One saw width makes every cut, and the same width separates the letters, so the name reads as a wall of fitted stone.',
 'Custom ultra-heavy capitals, defined by their slits rather than their strokes.'),
9:('Elements','Modern European design',(1150,300),('#4E5128','#E2DDD1','#F08A4B'),('#E2DDD1','#4E5128','#C9531D'),[('Olive','#4E5128'),('Warm grey','#E2DDD1'),('Tangerine','#F08A4B')],
 'Any letter that encloses a space is filled in. The As become triangles, and a, d and b become discs on a stem. Triangle, disc and quarter circle then form a kit of parts that can build patterns, signs and motion.',
 'Custom geometric upper and lower case, drawn from circles, triangles and a single stroke width.')}
@lru_cache(None)
def sample(n):
    if n==1: g=arcade();ps=[g[c] for c in 'AHMUB'];gp=150
    elif n==2: f=font('inter-tight','600-normal');ps=[glyph(f,c)[0] for c in 'Azhd'];gp=110
    elif n==3: g=thin();ps=[g[c] for c in 'AMDZU'];gp=200
    elif n==4: f=font('castoro-titling','400-normal');ps=[glyph(f,c)[0] for c in 'AZUB'];gp=170
    elif n==5: ps=[glyph(font('league-gothic','400-normal'),c,900)[0] for c in 'AM']+[glyph(font('fraunces','300-italic'),c,900)[0] for c in 'Azb'];gp=90
    elif n==6: f=font('cormorant-upright','500-normal');ps=[glyph(f,c)[0] for c in 'Ahzdb'];gp=130
    elif n==7: g=rev();ps=[g[c] for c in 'AMDZ'];gp=110
    elif n==8: g=mono8();ps=[g[c] for c in 'AMDB'];gp=90
    else: g=elem();ps=[g[c] for c in 'Aadhz'];gp=110
    return [(U(p),0) for p in row(ps,[gp]*9)]
def cols(v): return tuple(v[1:])+((v[1],) if len(v)<4 else ())+('#000',)
def mono(c,bg): return (c,c,bg,bg)
def avatar(n,s,v,x=''):
    it=SM(n) if s<64 else m3(30) if n==3 else MK(n);b=bnd(it);w,h=b[2]-b[0],b[3]-b[1];k=.70*s/math.hypot(w,h)
    if n==4: k*=1.05
    return f'<div style="width:{s}px;height:{s}px;border-radius:50%;background:{v[0]};display:flex;align-items:center;justify-content:center;flex:none;overflow:hidden;{x}">{_svg(it,cols(v),w=w*k,label="Profile picture")}</div>'
sh='box-shadow:0 1px 2px rgba(0,0,0,.12),0 12px 30px rgba(0,0,0,.12);'
H2='margin:0;font-size:24px;line-height:1.25;font-weight:600'
def concept(n):
    t,ref,(pw,ph),dk,lt,sw,idea,typ=C[n];F=FU(n);G=FS(n);K=MK(n);KS=m3(30) if n==3 else K
    head=f'<div style="height:140px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:48px"><h1 style="margin:0;font-size:56px;line-height:1.05;font-weight:500;letter-spacing:-.015em">{t}</h1><p style="{P}font-size:24px">{ref}</p></div>'
    hero=rowd([cell(fit(F,cols(dk),pw,ph),dk[0],1600)],760)
    r2=rowd([cell(fit(K,cols(lt),380,380,'Monogram'),lt[0],660),cell(fit(KS,cols(dk),190,190,'Monogram'),dk[0],320),cell(fit(G,cols(lt),470,260),lt[0],620)],520)
    ty=f'<div style="display:flex;gap:64px;padding:56px 64px;height:380px;flex:none;box-sizing:border-box;align-items:center"><div style="flex:0 0 820px">{fit(sample(n),(INK,)*4,820,230,"Typography sample")}</div><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:10px"><h2 style="{H2}">Typography</h2><p style="{P}">{typ}</p></div></div>'
    dark=lambda h:sum(int(h[i:i+2],16)*q for i,q in((1,.3),(3,.59),(5,.11)))<140
    sws=''.join(f'<div style="flex:1;background:{h};color:{"#FFFFFF" if dark(h) else INK};{"border:1px solid #D5D5D5;" if h=="#FFFFFF" else ""}box-sizing:border-box;padding:24px 28px;display:flex;flex-direction:column;justify-content:flex-end;font-size:20px;line-height:1.35"><b style="font-weight:600">{m}</b><span>{h}</span></div>' for m,h in sw)
    bw=rowd([cell(fit(G,mono('#000000','#FFFFFF'),330,170),'#FFFFFF',480,'border-top:1px solid #D5D5D5;border-bottom:1px solid #D5D5D5;'),cell(fit(G,mono('#FFFFFF','#000000'),330,170),'#000000',480),f'<div style="flex:1;display:flex">{sws}</div>'],280)
    tile=lambda v,c:f'<div style="flex:1 1 0;min-width:0;height:170px;background:{v[0]};display:flex;align-items:center;justify-content:center;overflow:hidden">{c}</div>'
    ig=f'<div style="flex:0 0 560px;min-width:0;max-width:560px;overflow:hidden;background:#FFFFFF;{sh}"><div style="display:flex;align-items:center;gap:26px;padding:26px 28px">{avatar(n,132,dk)}<div style="display:flex;flex-direction:column;gap:2px;font-size:19px;line-height:1.4"><b style="font-weight:600;font-size:22px">Ahmad Alzu’bi</b><span>[YOUR BIO]</span></div><div style="flex:1"></div>{avatar(n,44,dk)}</div><div style="display:flex;gap:3px">{tile(lt,fit(KS,cols(lt),110,110,"Monogram"))}{tile(dk,fit(G,cols(dk),150,110))}{tile(lt,_svg(K,cols(lt),h=330,label="Monogram, cropped"))}</div></div>'
    card=lambda bg,c:f'<div style="flex:1 1 0;min-width:0;height:257px;background:{bg};{sh}display:flex;box-sizing:border-box;{c}</div>'
    cf=card(dk[0],f'align-items:center;justify-content:center">{fit(KS,cols(dk),150,130,"Monogram")}')
    cb=card(lt[0],f'padding:32px;flex-direction:column;justify-content:space-between;color:{lt[1]}">{fit(G,cols(lt),240,96)}<div style="font-size:16px;line-height:1.45">[YOUR TITLE]<br>[PHONE]<br>[EMAIL]</div>')
    app=f'<div style="flex:1;background:#E9E9E7;display:flex;align-items:center;gap:36px;padding:0 64px;box-sizing:border-box">{ig}{cf}{cb}</div>'
    why=f'<div style="padding:44px 64px;display:flex;gap:64px"><h2 style="margin:0;font-size:24px;font-weight:600;flex:0 0 220px">The idea</h2><p style="{P}font-size:26px;line-height:1.42;max-width:1120px">{idea}</p></div>'
    board(f'R2-{n}-{t.replace(" ","")}',t,2830,head+hero+why+r2+ty+bw+app)
# overview
g=''
for i,n in enumerate(range(1,10)):
    v=C[n][3];g+=f'<div style="background:{v[0]};height:400px;display:flex;align-items:center;justify-content:center">{fit(FS(n) if n==3 else FU(n),cols(v),380,250)}</div>'
board('R2-Collection','The collection',1390,f'<div style="height:190px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:80px"><h1 style="margin:0;font-size:56px;line-height:1.05;font-weight:500;letter-spacing:-.015em;flex:none">Nine new ideas for one name</h1><p style="{P}font-size:24px;max-width:640px">Each has its own reason to exist, its own alphabet and its own colour. Nothing carries over from round one.</p></div><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));flex:none">{g}</div>')
for n in C: concept(n)
V={1:('A picture and two initials at once. It has a sense of place, and it still reads at 16 px.','The tall capitals need room to breathe.','Lead'),
5:('The most alive. It could front a magazine, a film or a talk.','Needs two colours. In one, the monogram breaks up when small.','Runner-up'),
7:('The best wordmark. Impossible to mistake for another.','The thin legs fade under about 24 px.','Runner-up'),
2:('The clearest and the most flexible.','Closest to what a good company might already have.','Strong for a business'),
8:('Biggest impact per square centimetre.','Loud. Hard to use softly.','Strong for a campaign'),
9:('Friendly and modular, made for motion.','Less authority than the brief asks for.','Strong for a studio'),
4:('Instant trust, and lovely on paper.','Needs its simplified drawing on screens.','Strong for finance'),
6:('Meaningful, with a pattern built in.','Shows A but not Z.','Better as a pattern'),
3:('The most elegant when large.','Hairlines nearly disappear on phones.','Print only')}
rows=''
for n,(a,b,c) in V.items():
    top=n==1;v=('#A9472A','#F0DFC4','#F0DFC4','#A9472A') if top else ('#F4F3F0',INK,INK,'#F4F3F0');cc=mono(v[1],v[0])
    f=lambda s:fit(SM(n) if s<48 else MK(n),cc,s*1.35,s,f'Monogram at {s} pixels')
    rows+=f'<div style="display:grid;grid-template-columns:210px 250px minmax(0,1fr) minmax(0,1fr) 210px;column-gap:36px;align-items:center;height:{150 if top else 124}px;padding:0 64px;box-sizing:border-box;background:{v[0]};color:{v[1] if top else INK};border-top:1px solid #D2D0CA"><h2 style="{H2}">{C[n][0]}</h2><div style="display:flex;align-items:center;gap:22px">{f(72)}{f(32)}{f(16)}</div><p style="{P}">{a}</p><p style="{P}">{b}</p><p style="{P}font-weight:600">{c}</p></div>'
board('R2-Verdict','Verdict',1420,f'<div style="padding:60px 64px 40px;display:flex;justify-content:space-between;gap:80px;align-items:flex-end"><h1 style="margin:0;font-size:56px;line-height:1.05;font-weight:500;letter-spacing:-.015em;flex:0 0 620px">Arcade is the one to take forward.</h1><p style="{P}font-size:24px">Judged on four questions: is there an idea, does it belong to this name, does it survive a phone screen, and would you remember it tomorrow?</p></div><div style="display:grid;grid-template-columns:210px 250px minmax(0,1fr) minmax(0,1fr) 210px;column-gap:36px;padding:0 64px 12px;font-size:20px"><span></span><span>At 72, 32 and 16 px</span><span>Strength</span><span>Weakness</span><span>Decision</span></div>{rows}','#F4F3F0')
# index: keep round 1 exactly as read, add a second page
ix=json.load(open(sys.argv[2]));ix['pages']=[dict(id='r2',name='Round 2'),dict(id='r1',name='Round 1')]
for v in list(ix['boards'].values())+list(ix['notes'].values()): v['page']='r1'
for name,t,h in BO:
    if name=='R2-Collection':x,y=0,0
    elif name=='R2-Verdict':x,y=1680,0
    else: i=int(name.split('-')[1])-1;x,y=(i%5)*1680,1900+(i//5)*2970
    ix['boards'][name+'.dc.html']=dict(x=x,y=y,w=1600,h=h,title=t,page='r2');ix['order'].append(name+'.dc.html')
ix['notes']['r2t']=dict(x=0,y=1560,text='Nine concepts',kind='title1',maxW=8320,page='r2');ix['launch']=dict(view='canvas',page='r2')
json.dump(ix,open(f'{OUT}/canvas.json','w'),indent=1,ensure_ascii=False)
