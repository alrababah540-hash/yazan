import json,sys,os
from hands import *
from comp import svg,bnd
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);BO=[]
def fit(it,c,W,H,label="Ahmad Alzu'bi",**k):
    b=bnd(it);return svg(it,(c,),w=min(W,H*(b[2]-b[0])/(b[3]-b[1])),label=label,**k)
def board(name,title,h,body):
    open(f'{OUT}/{name}.dc.html','w').write(f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap">
<style>
body{{margin:0}}
a{{color:#141414}}a:hover{{color:#555555}}
</style>
</helmet>
<div style="width:1600px;height:{h}px;box-sizing:border-box;background:#FFFFFF;color:#141414;font-family:'IBM Plex Sans Arabic',Helvetica,Arial,sans-serif;font-size:22px;line-height:1.45;display:flex;flex-direction:column;overflow:hidden">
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
P='margin:0;text-wrap:pretty;';H1='margin:0;font-size:56px;line-height:1.05;font-weight:500;'
# title, dark ground, ink on dark, light ground, ink on light, colour names, text
C={1:('كحلي ليلي','#0A1230','#F4F1EA'),2:('أسود','#0B0B0C','#F1EDE4'),3:('عنّابي','#3B0710','#F6E7DC'),4:('أخضر غابة','#06261D','#EFE9D6'),5:('بترولي','#04262E','#E8F1EF'),6:('باذنجاني','#270B2C','#F3E6EE'),7:('بنّي قهوة','#24120A','#F3E3CC'),8:('نيلي','#16104A','#ECEBFF'),9:('زيتي','#1F2409','#F1EFD2'),10:('قرميدي','#4A1605','#FBE9DA'),
11:('أسود وذهبي','#0B0B0C','#D9B26A'),12:('كحلي وذهبي','#0A1230','#D9B26A'),13:('أخضر وذهبي','#06261D','#D9B26A'),14:('عنّابي وذهبي','#3B0710','#D9B26A')}
head=lambda t,x,h=200:f'<div style="height:{h}px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center;justify-content:space-between;gap:80px"><h1 style="{H1};line-height:1.3;flex:none;white-space:nowrap">{t}</h1><p style="{P}max-width:760px;font-size:24px;line-height:1.6">{x}</p></div>'
def tile(k,ck,h,W,H,num=True):
    nm,g,i=C[ck];return f'<div style="background:{g};color:{i};height:{h}px;box-sizing:border-box;padding:26px 32px;display:flex;flex-direction:column;justify-content:space-between"><div style="font-size:30px;line-height:1;font-weight:500;height:30px">{k if num else ""}</div><div style="display:flex;justify-content:center">{fit(get(k),i,W,H)}</div><div style="display:flex;justify-content:space-between;font-size:20px;line-height:1.3"><span>{nm}</span><span dir="ltr">{g}</span></div></div>'
grid=lambda n,c:f'<div style="display:grid;grid-template-columns:repeat({n},minmax(0,1fr));flex:none">{c}</div>'
MN={3:lambda:mon(N,60),2:lambda:mon(N,60),5:lambda:mon('bad-script',30)};mo=lru_cache(None)(lambda n:MN[n]())
def pic(n,s,r=True):
    _,g,i=C[n];it=mo(n);b=bnd(it);w,h=b[2]-b[0],b[3]-b[1];return f'<div style="width:{s}px;height:{s}px;{"border-radius:50%;" if r else ""}background:{g};display:flex;align-items:center;justify-content:center;flex:none">{svg(it,(i,),w=w*.74*s/math.hypot(w,h),label="Az")}</div>'
sh='box-shadow:0 1px 2px rgba(0,0,0,.12),0 12px 30px rgba(0,0,0,.12);'
def con(n,t,x):
    nm,g,i=C[n];s=get(n);cd=lambda bg,c:f'<div style="flex:0 0 440px;height:252px;background:{bg};{sh}box-sizing:border-box;display:flex;{c}</div>'
    use=f'<div style="height:420px;flex:none;background:#E9E9E7;display:flex;align-items:center;justify-content:space-between;padding:0 64px;box-sizing:border-box"><div style="display:flex;align-items:center;gap:28px">{pic(n,220)}{pic(n,80)}</div>'+cd(g,f'align-items:center;justify-content:center">{fit(s,i,320,170)}')+cd('#FFFFFF',f'align-items:center;justify-content:space-between;padding:32px;direction:ltr;font-size:17px">{fit(s,g,190,150)}<div style="line-height:1.5">[YOUR TITLE]<br>[PHONE]<br>[EMAIL]</div>')+'</div>'
    board(f'R4-Pick{n}',t,2000,head(t,x)+rowd([cell(fit(s,i,1100,640),g)],820)+rowd([cell(fit(s,g,400,260),i),cell(fit(s,'#000000',400,260),'#FFFFFF'),cell(fit(s,'#FFFFFF',400,260),'#000000')],560)+use)
board('R4-Stacked','كلمتين فوق بعض',2600,head('كلمتين فوق بعض','عشر طرق لكتابة الاسمين فوق بعض، بنفس روح الخط اللي اخترته. احكيلي الرقم اللي عجبك.')+grid(2,''.join(tile(n,n,480,560,290) for n in S)))
board('R4-OneLine','على سطر واحد',960,head('على سطر واحد','أربع نسخ على سطر واحد، بحبر ذهبي على ألوان غامقة.')+grid(2,''.join(tile(n,n,380,600,200) for n in L)))
board('R4-Colours','الألوان الغامقة',1640,head('نفس التوقيع بتسعة ألوان','أي لون من هدول بيركب على أي توقيع. اختار الرقم واللون كل واحد لحاله.')+grid(3,''.join(tile(3,c,480,400,260,False) for c in(1,2,3,4,5,6,7,8,10))))
con(3,'رقم 3، حرف واحد لاسمين','حرف A كبير واحد بيبدأ أحمد والزعبي مع بعض. هاد اختياري الأول.')
con(2,'رقم 2، فوق بعض مع خط','أقرب واحد للتصميم اللي عجبك: نفس الخط ونفس الشحطة، بس الاسمين فوق بعض.')
con(5,'رقم 5، طويل ونحيف','حروف أطول وأنحف، شكله أهدى وأفخم.')
if __name__=='__main__':
    ix=json.load(open(sys.argv[2]));ix['pages'].insert(0,dict(id='r4',name='Round 4, stacked and deeper'));ix['launch']=dict(view='canvas',page='r4')
    pos=[(0,0),(1680,0),(3360,0),(0,2740),(1680,2740),(3360,2740)]
    for (name,t,h),(x,y) in zip(BO,pos): ix['boards'][name+'.dc.html']=dict(x=x,y=y,w=1600,h=h,title=t,page='r4');ix['order'].append(name+'.dc.html')
    json.dump(ix,open(f'{OUT}/canvas.json','w'),indent=1,ensure_ascii=False);J=[]
    for f in('../svg','../png'): os.makedirs(f,exist_ok=True)
    for n in ALL:
        k=f'{n:02d}-'+('stacked' if n in S else 'line')
        for c,q in(('deep',C[n][1]),('light',C[n][2]),('black','#000000'),('white','#FFFFFF')):
            open(f'../svg/{k}-{c}.svg','w').write(svg(get(n),(q,),standalone=True))
            if c in('deep','white'): J.append(dict(out=f'png/{k}-{c}.png',w=1600,svg=svg(get(n),(q,),w=1600,label='')))
    for n in MN: J.append(dict(out=f'png/{n:02d}-profile-1080.png',w=1080,h=1080,svg=pic(n,1080,False)))
    json.dump(J,open(sys.argv[3],'w'))
