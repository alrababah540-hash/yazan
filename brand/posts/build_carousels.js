// Three carousels, one outfit each. Every carousel is one long picture cut into 1080x1350 slides, so photos, line and
// base band run on from slide to slide. Usage: node build_carousels.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('../palette.json');
const sig=fs.readFileSync(path.join(__dirname,'../signature/think_with_beige.svg'),'utf8');
const im=(n,t)=>`data:image/${t};base64,`+fs.readFileSync(path.join(__dirname,'photos',n)).toString('base64');
const BASE=1200;
// photo: [number, panel x, panel width, panel top, scale, image left, image top]
const sets=[
 {dir:'1_where',n:3,bg:p.beige,ink:p.deep_green,band:p.dark_green,line:p.deep_green,
  ph:[[3,0,1170,600,1.12,-40,40],[2,1170,1080,540,1,1167,300],[4,2250,990,590,1,2200,110]],
  path:'M-20 572 C 300 572 520 572 720 552 S 1080 462 1250 470 S 1600 520 1800 512 S 2230 452 2420 470 S 2800 548 3260 520',dots:[[1250,470],[2420,470]],
  tx:[['Before how much, ask where.','Two questions that come before the price.',108,560],['Who wants to live here?','Look at jobs, schools and transport nearby. That demand is what pays your rent.',88],['Who buys it from you next?','Count the units being built nearby. They will compete with yours on the day you sell.',88]],
  end:'Save this for your next viewing.'},
 {dir:'2_when',n:4,bg:p.dark_green,ink:p.beige,band:p.deep_green,line:p.stone,
  ph:[[7,0,1140,590,1.06,0,320],[8,1140,1060,560,1,1137,215],[6,2200,1070,560,1,2186,-40],[5,3270,1050,560,1,3252,0]],
  path:'M-20 430 C 300 430 800 530 1210 530 S 1950 480 2290 470 S 3000 432 3372 432 S 3950 440 4340 545',dots:[[1210,530],[2290,470],[3372,432]],
  tx:[['Know when to buy, and when to sell.','Three signals to read first.',104],['Buy when rents lead.','Rents rising faster than prices? Your yield is improving.',92],['Hold while it pays.','Your net yield still beats your other options. No reason to rush out.',92],['Sell before supply lands.','Many handovers due nearby? Buyers will soon have more choice. Move first.',92]],
  end:'Save this for later.'},
 {dir:'3_numbers',n:3,bg:p.beige,ink:p.deep_green,band:p.dark_green,line:p.deep_green,
  ph:[[1,0,1170,500,1.12,-20,10],[9,1170,1080,646,1.05,1150,185]],
  path:'',dots:[],
  tx:[['The ad says <i>7.2%</i>.','Rent of 90,000 on a price of 1,250,000.',112],['You keep <i>5.7%</i>.','After 16,000 a year in running costs, and 50,000 in buying costs.',112]],
  sheet:1,end:'Save this before you sign.'}];
const html=o=>{const W=o.n*1080;return `<!doctype html><html lang=en><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;500;600"><style>
*{box-sizing:border-box;margin:0}body{width:${W}px;height:1350px;background:${o.bg};color:${o.ink};font-family:Manrope;position:relative;overflow:hidden}div,img,svg.l{position:absolute}
h2{font:400 90px/1.05 Marcellus;letter-spacing:-.015em;text-wrap:balance}h2 i{font:500 .93em/1 Manrope;letter-spacing:-.045em}.t p{font-size:36px;line-height:1.4;margin-top:22px;max-width:800px;text-wrap:pretty}
.stage{left:0;top:0;width:${W}px;height:${BASE}px;overflow:hidden}.tw{overflow:hidden}
.band{left:0;top:${BASE}px;width:${W}px;height:150px;background:${o.band};color:${p.beige}}.k{top:52px;font-size:32px;line-height:1.4}.s{top:32px;width:430px}.s svg{display:block;width:100%}
.sheet{left:2250px;top:0;width:990px;height:${BASE}px;background:${p.dark_green};color:${p.beige};padding:80px 80px 0 70px}.sheet p,.sheet div,.sheet h2{position:static}
.r{display:flex;justify-content:space-between;align-items:baseline;font-size:38px;padding:40px 0;border-bottom:2px solid ${p.stone}}.r b{font-weight:500;font-size:46px}.big b{font-size:120px;letter-spacing:-.04em;line-height:1}.big{border:0;padding-top:58px}</style>
<div class=stage>${o.ph.map(([i,x,w,top,s,L,T])=>`<div class=tw style="left:${x}px;top:${top}px;width:${w}px;height:${BASE-top}px"><img src="${im(`bg${i}.jpg`,'jpeg')}" style="left:${L-x}px;top:${T-top}px;width:${1086*s}px"></div>`).join('')}
${o.path?`<svg class=l style="left:0;top:0" width=${W} height=${BASE}><path d="${o.path}" fill=none stroke="${o.line}" stroke-width=5 />${o.dots.map(([x,y])=>`<circle cx=${x} cy=${y} r=15 fill="${p.beige}" stroke="${p.deep_green}" stroke-width=5 />`).join('')}</svg>`:''}
${o.ph.map(([i,x,w,top,s,L,T])=>`<img src="${im(`fg${i}.png`,'png')}" style="left:${L}px;top:${T}px;width:${1086*s}px;filter:drop-shadow(0 6px 14px rgba(46,43,28,.28))">`).join('')}</div>
${o.tx.map(([h,b,z,mw],i)=>`<div class=t style="left:${i*1080+72}px;top:72px;width:${mw||900}px"><h2 style="font-size:${z}px">${h}</h2><p>${b}</p></div>`).join('')}
${o.sheet?`<div class=sheet><h2 style="font-size:92px">Run it yourself.</h2><p style="font-size:36px;margin:22px 0 34px">An example, in AED.</p>${[['Yearly rent','90,000'],['Minus running costs','16,000'],['What you keep','74,000'],['Price plus buying costs','1,300,000']].map(([a,b])=>`<div class=r>${a}<b>${b}</b></div>`).join('')}<div class="r big"><span>74,000 ÷ 1,300,000</span><b>5.7%</b></div></div>`:''}
<div class=band>${[...Array(o.n).keys()].map(i=>`<div class=k style="left:${i*1080+72}px">${i==o.n-1?o.end:(i+1)+'/'+o.n}</div><div class=s style="left:${i*1080+1080-72-430}px">${sig}</div>`).join('')}</div>`};
(async()=>{const b=await chromium.launch();await Promise.all(sets.map(async o=>{const g=await b.newPage({viewport:{width:o.n*1080,height:1350},deviceScaleFactor:2});await g.setContent(html(o),{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);
 const d=path.join(__dirname,'carousels',o.dir);fs.mkdirSync(d,{recursive:true});for(let i=0;i<o.n;i++)await g.screenshot({path:path.join(d,`slide_${i+1}.png`),clip:{x:i*1080,y:0,width:1080,height:1350}});}));await b.close()})();
