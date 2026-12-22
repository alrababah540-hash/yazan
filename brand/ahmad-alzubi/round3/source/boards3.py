import json,sys,os
from sign import *
from comp import svg,bnd
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
SG=lru_cache(None)(sig);MO=lru_cache(None)(mono);BO=[]
def fit(it,c,W,H,label="Ahmad Alzu'bi",**k):
    b=bnd(it);return svg(it,(c,),w=min(W,H*(b[2]-b[0])/(b[3]-b[1])),label=label,**k)
def board(name,title,h,body):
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
<div style="width:1600px;height:{h}px;box-sizing:border-box;background:#FFFFFF;color:#141414;font-family:'Instrument Sans',Helvetica,Arial,sans-serif;font-size:22px;line-height:1.45;display:flex;flex-direction:column;overflow:hidden">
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
cell=lambda c,bg,x='':f'<div style="flex:1 1 0;min-width:0;box-sizing:border-box;background:{bg};display:flex;align-items:center;justify-content:center;{x}">{c}</div>'
rowd=lambda cs,h:f'<div style="display:flex;height:{h}px;flex:none">{"".join(cs)}</div>'
P='margin:0;text-wrap:pretty;';H1='margin:0;font-size:56px;line-height:1.05;font-weight:500;letter-spacing:-.015em'
# title, dark ground, ink on dark, light ground, ink on light, colour names, text
C={1:('Fountain pen','#14213D','#F6F1E7','#F6F1E7','#14213D',('Ink blue','Paper'),'The classic signature. The last stroke leaves the i, loops back and runs under the family name in one movement.'),
2:('Everyday hand','#1F1F1F','#FFFFFF','#FFFFFF','#1F1F1F',('Pencil black','White'),'Plain, honest handwriting, as if you had just written it on a note. The easiest of the six to read.'),
3:('Formal ink','#4A0F1E','#F3E3DA','#F3E3DA','#4A0F1E',('Bordeaux','Rose paper'),'Steep, fine and fast, in the tradition of old letters and deeds. The tall strokes do the decorating, so it needs no underline.'),
4:('Brush','#0F3B34','#EFE8D8','#EFE8D8','#0F3B34',('Deep teal','Linen'),'Painted with a loaded brush. The heaviest of the six, so it holds on video, signs and clothing.'),
5:('Two lines','#5B4636','#F1E9DF','#F1E9DF','#5B4636',('Walnut','Cream'),'Wide, airy letters with the family name tucked under the first. The most relaxed and the most personal.'),
6:('Quick marker','#1B2FBF','#FFFFFF','#FFFFFF','#1B2FBF',('Marker blue','White'),'Signed in a hurry by someone who signs often. The underline turns back twice and draws a Z for Alzu’bi.')}
sh='box-shadow:0 1px 2px rgba(0,0,0,.12),0 12px 30px rgba(0,0,0,.12);'
def av(n,s):
    _,d_,i,*_r=C[n];it=MO(n);b=bnd(it);w,h=b[2]-b[0],b[3]-b[1];return f'<div style="width:{s}px;height:{s}px;border-radius:50%;background:{d_};display:flex;align-items:center;justify-content:center;flex:none">{svg(it,(i,),w=w*.74*s/math.hypot(w,h),label="Profile picture")}</div>'
def con(n):
    t,g,i,g2,i2,nm,tx=C[n];s=SG(n);m=MO(n);bd='border-top:1px solid #DADADA;border-bottom:1px solid #DADADA;' if g2=='#FFFFFF' else ''
    head=f'<div style="height:170px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:80px"><h1 style="{H1};flex:none">{t}</h1><p style="{P}max-width:820px;font-size:24px">{tx}</p></div>'
    hero=rowd([cell(fit(s,i,1200,520),g)],760)
    mid=rowd([cell(fit(s,i2,640,280),g2,bd),cell(fit(m,i2,330,260,'Initials'),g2,bd+'border-left:1px solid #DADADA;')],420)
    sw=lambda h,a,c:f'<div style="flex:1 1 0;background:{h};color:{c};box-sizing:border-box;padding:24px 28px;display:flex;flex-direction:column;justify-content:flex-end;font-size:20px;line-height:1.35;{"border-bottom:1px solid #DADADA;" if h=="#FFFFFF" else ""}"><b style="font-weight:600">{a}</b><span>{h}</span></div>'
    bw=f'<div style="display:flex;height:270px;flex:none">{cell(fit(s,"#000000",420,170),"#FFFFFF")}{cell(fit(s,"#FFFFFF",420,170),"#000000")}<div style="flex:1 1 0;display:flex">{sw(g,nm[0],"#FFFFFF")}{sw(g2,nm[1],"#141414")}</div></div>'
    cd=lambda bg,c:f'<div style="flex:0 0 420px;height:240px;background:{bg};{sh}box-sizing:border-box;display:flex;{c}</div>'
    use=f'<div style="flex:1;background:#E9E9E7;display:flex;align-items:center;justify-content:space-between;padding:0 64px;box-sizing:border-box"><div style="display:flex;align-items:center;gap:28px">{av(n,220)}{av(n,80)}</div>'+cd(g,f'align-items:center;justify-content:center">{fit(s,i,320,150)}')+cd('#FFFFFF',f'flex-direction:column;justify-content:space-between;padding:32px;font-size:17px">{fit(s,i2,230,90)}<div style="line-height:1.45">Ahmad Alzu’bi<br>[YOUR TITLE]<br>[PHONE]</div>')+'</div>'
    board(f'R3-{n}-{t.replace(" ","")}',t,2030,head+hero+mid+bw+use)
g=''.join(f'<div style="background:{C[n][1]};height:480px;display:flex;align-items:center;justify-content:center">{fit(SG(n),C[n][2],620,300)}</div>' for n in C)
board('R3-Collection','Six signatures',1640,f'<div style="height:200px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:80px"><h1 style="{H1};flex:none">Six ways to sign your name</h1><p style="{P}font-size:24px;max-width:640px">No built letters and no symbols. Just Ahmad Alzu’bi, written by six different hands.</p></div><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));flex:none">{g}</div>')
for n in C: con(n)
if __name__=='__main__':
    ix=json.load(open(sys.argv[2]));ix['pages'].insert(0,dict(id='r3',name='Round 3, signatures'));ix['launch']=dict(view='canvas',page='r3')
    for name,t,h in BO:
        i=-1 if 'Coll' in name else int(name.split('-')[1])-1
        ix['boards'][name+'.dc.html']=dict(x=0 if i<0 else (i%3)*1680,y=0 if i<0 else 1780+(i//3)*2170,w=1600,h=h,title=t,page='r3');ix['order'].append(name+'.dc.html')
    json.dump(ix,open(f'{OUT}/canvas.json','w'),indent=1,ensure_ascii=False)
    J=[]
    for f in('../svg','../png'): os.makedirs(f,exist_ok=True)
    for n,v in C.items():
        k=f'{n}-{v[0].lower().replace(" ","-")}'
        for part,it in(('signature',SG(n)),('initials',MO(n))):
            for c,q in(('colour',v[4]),('black','#000000'),('white','#FFFFFF')):
                open(f'../svg/{k}-{part}-{c}.svg','w').write(svg(it,(q,),standalone=True))
                if part=='signature': J.append(dict(out=f'png/{k}-{c}.png',w=2000,svg=svg(it,(q,),w=2000,label='')))
        J.append(dict(out=f'png/{k}-profile-1080.png',w=1080,h=1080,svg=av(n,1080).replace('border-radius:50%;','')))
    json.dump(J,open(sys.argv[3],'w'))
