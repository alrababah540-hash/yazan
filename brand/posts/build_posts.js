// Three posts, one outfit each (brown blazer 3 photos, white 4, black 2). Every photo is a "tower"; the subject breaks out of it. Usage: node build_posts.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('../palette.json');
const v=n=>fs.readFileSync(path.join(__dirname,'../signature',n+'.svg'),'utf8');
const im=(n,t)=>`data:image/${t};base64,`+fs.readFileSync(path.join(__dirname,'photos',n)).toString('base64');
const BASE=990;
// tower: [photo, x, width, top, scale, source x placed at tower centre, source y placed at the base line, stack order]
const posts=[
 {f:'post_1_where',bg:p.beige,ink:p.deep_green,h:'Where comes<br>before<br>how much.',hs:100,hx:60,hy:62,
  t:[[4,0,340,600,.60,700,1180,1],[3,340,330,455,.66,735,1130,2],[2,670,410,300,.98,640,1005,3]],
  c:[['Demand','Who rents here, and why they stay.'],['Supply','What hands over nearby next.'],['Exit','Who will buy it from you later.']]},
 {f:'post_2_when',bg:p.dark_green,ink:p.beige,base:p.deep_green,h:'Know when<br>to buy, and<br>when to sell.',hs:96,hx:60,hy:62,
  t:[[5,0,240,730,.62,725,1000,1],[6,240,260,650,.70,780,1090,2],[8,500,250,530,.66,790,1060,3],[7,750,330,330,.80,660,1060,4]],
  c:[['Wait','Prices are running ahead of rents.'],['Buy','Rents are rising faster than prices.'],['Hold','Net yield still beats your other options.'],['Sell','New supply is coming, or your target is met.']]},
 {f:'post_3_numbers',bg:p.beige,ink:p.deep_green,h:'The ad says <i>7.2%</i>.<br>You keep <i>5.7%</i>.',hs:104,hx:60,hy:62,
  t:[[1,0,540,430,.74,397,1240,2],[9,540,540,547,.80,690,1010,1]],
  c:[['7.2%','Rent ÷ price, as advertised.'],['5.7%','After running costs and buying costs.']],
  note:'Example: price AED 1,250,000. Yearly rent 90,000, running costs 16,000. Buying costs 50,000.'}];
const html=o=>`<!doctype html><html lang=en><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;500;600"><style>
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:${o.bg};color:${o.ink};font-family:Manrope;position:relative;overflow:hidden}div,img{position:absolute}
h1{position:absolute;font:400 ${o.hs}px/1.04 Marcellus;letter-spacing:-.015em;left:${o.hx}px;top:${o.hy}px;white-space:nowrap}
h1 i{font:500 .93em Manrope;letter-spacing:-.045em}.stage{left:0;top:0;width:1080px;height:${BASE}px;overflow:hidden}.tw{overflow:hidden}
.base{left:0;top:${BASE}px;width:1080px;height:${1350-BASE}px;background:${o.base||p.dark_green};color:${p.beige}}
.c b{position:static;display:block;font:400 ${o.note?62:46}px/1.1 Marcellus;margin-bottom:8px}.num b{font:500 60px/1.1 Manrope;letter-spacing:-.03em}.c{font-size:27px;line-height:1.35;top:38px}
.s{right:52px;bottom:24px;width:400px}.s svg{display:block;width:100%}.n{left:60px;bottom:44px;width:500px;font-size:21px;line-height:1.4}</style>
<h1>${o.h}</h1><div class=stage>${[...o.t].sort((a,b)=>a[7]-b[7]).map(([i,x,w,top,s,sx,sy])=>{const L=x+w/2-sx*s,T=BASE-sy*s,W=1086*s;
 return `<div class=tw style="left:${x}px;top:${top}px;width:${w}px;height:${BASE-top}px"><img src="${im(`bg${i}.jpg`,'jpeg')}" style="left:${L-x}px;top:${T-top}px;width:${W}px"></div>`}).join('')}${[...o.t].sort((a,b)=>a[7]-b[7]).map(([i,x,w,top,s,sx,sy])=>`<img src="${im(`fg${i}.png`,'png')}" style="left:${x+w/2-sx*s}px;top:${BASE-sy*s}px;width:${1086*s}px;filter:drop-shadow(0 6px 14px rgba(46,43,28,.28))">`).join('')}</div>
<div class=base>${o.c.map(([a,b],i)=>`<div class="c ${o.note?'num':''}" style="left:${i?o.t[i][1]+24:60}px;width:${o.t[i][2]-(i?40:70)}px${o.t.length>3?';font-size:24px':''}"><b>${a}</b>${b}</div>`).join('')}${o.note?`<div class=n>${o.note}</div>`:''}<div class=s>${v('think_with_beige')}</div></div>`;
(async()=>{const b=await chromium.launch();await Promise.all(posts.map(async o=>{const g=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await g.setContent(html(o),{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:path.join(__dirname,o.f+'.png')});}));await b.close()})();
