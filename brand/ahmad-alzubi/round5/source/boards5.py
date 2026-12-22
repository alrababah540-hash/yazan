import json,sys,os
from parts import *
import base64
from PIL import Image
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
<div style="width:1600px;height:{h}px;box-sizing:border-box;background:#050506;color:#F2F2F2;font-family:'IBM Plex Sans Arabic',Helvetica,Arial,sans-serif;font-size:22px;line-height:1.45;display:flex;flex-direction:column;overflow:hidden">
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
ST=sys.argv[4]
def img(f,w,alt,css='',q=88):
    import io;a=Image.open(f).convert('RGB');a=a.resize((w,a.height*w//a.width),3);b=io.BytesIO();a.save(b,'JPEG',quality=q);return f'<img alt="{alt}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}" style="display:block;{css}">'
NM=[('hand','اليد والحديد','حرف A مكتوب بالإيد من ذهب، والباقي بلاتينيوم'),('ingot','السبيكة','كتلة وحدة، بلاتينيوم فوق وذهب تحت'),('pillar','العمود','حرف A صلب بطول السطرين بيبدأ الاسمين'),('signed','الختم','Ahmad بالإيد فوق ALZU’BI صلب'),('stride','الشحطة','حروف عريضة وتحتها شحطة التوقيع'),('roman','النقش','حروف منقوشة والفاصلة ذهب')]
FL=lambda n:[(p,0 if m=='P' else 1) for p,m,_ in V[n]]
def flat(n,c,W,H):
    it=FL(n);b=bnd(it);return svg(it,c,w=min(W,H*(b[2]-b[0])/(b[3]-b[1])),label="Ahmad Alzu'bi")
PL,GD='#D3D8DE','#D6A548'
if __name__=='__main__':
    g=''.join(f'<div style="position:relative;height:620px;background:#050506">{img(f"{ST}/{n}.jpg",1200,t,"width:800px;height:500px")}<div style="padding:12px 40px 0;display:flex;gap:20px;align-items:baseline"><span style="font-size:30px;font-weight:500;color:{GD}">{i+1}</span><span style="font-size:26px;font-weight:500">{t}</span><span style="font-size:20px;color:#B9BDC3">{x}</span></div></div>' for i,(n,t,x) in enumerate(NM))
    board('R5-Metal','بلاتينيوم وذهب',2060,f'<div style="height:200px;flex:none;box-sizing:border-box;padding:0 64px;display:flex;align-items:center"><h1 style="{H1};line-height:1.3">بلاتينيوم وذهب على أسود</h1></div><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));flex:none">{g}</div>')
    fc=lambda c,bg:cell(flat('hand',c,400,210),bg)
    pic=lambda s:img('../png/profile-1080.png',s*2,'صورة البروفايل',f'width:{s}px;height:{s}px;border-radius:50%;flex:none',92)
    card=f'<div style="width:480px;height:275px;overflow:hidden;flex:none;box-shadow:0 14px 40px rgba(0,0,0,.35)">{img(f"{ST}/hand.jpg",960,"بطاقة","width:480px;height:300px;margin-top:-12px",92)}</div>'
    board('R5-Pick','اليد والحديد',2000,img(f'{ST}/hand.jpg',1600,"Ahmad Alzu'bi",'width:1600px;height:1000px;flex:none',90)+rowd([fc((PL,GD),'#000000'),fc(('#0B0B0C','#9C6F14'),'#FFFFFF'),fc(('#000000','#000000'),'#FFFFFF')],420)+f'<div style="height:580px;flex:none;background:#CFCDC9;display:flex;align-items:center;justify-content:space-around;box-sizing:border-box;padding:0 64px">{pic(320)}{pic(110)}{card}</div>')
    ix=json.load(open(sys.argv[2]));ix['pages'].insert(0,dict(id='r5',name='Round 5, platinum and gold'));ix['launch']=dict(view='canvas',page='r5')
    for i,(name,t,h) in enumerate(BO): ix['boards'][name+'.dc.html']=dict(x=i*1680,y=0,w=1600,h=h,title=t,page='r5');ix['order'].append(name+'.dc.html')
    json.dump(ix,open(f'{OUT}/canvas.json','w'),indent=1,ensure_ascii=False)
    os.makedirs('../svg',exist_ok=True)
    for n in V:
        for c,q in(('metal-on-dark',(PL,GD)),('ink-on-light',('#0B0B0C','#9C6F14')),('black',('#000000','#000000')),('white',('#FFFFFF','#FFFFFF'))): open(f'../svg/{n}-{c}.svg','w').write(svg(FL(n),q,standalone=True))
