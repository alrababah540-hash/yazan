// Three carousels that spell a word: one giant letter per slide, BUY / WHEN / NET. The letter is a window onto the photo
// and the subject steps out of it. The next letter always peeks in at the right edge. Usage: node build_letters.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('../palette.json');
const sig=fs.readFileSync(path.join(__dirname,'../signature/think_with_beige.svg'),'utf8');
const im=(n,t)=>`data:image/${t};base64,`+fs.readFileSync(path.join(__dirname,'photos',n)).toString('base64');
const BASE=1200,TOP=470,H=BASE-TOP;
const poly=a=>'M'+a.map(q=>q.map(n=>n.toFixed(1)).join(' ')).join('L')+'Z';
const rr=(x,y,w,h,r)=>`M${x} ${y}H${x+w-r}A${r} ${r} 0 0 1 ${x+w} ${y+r}V${y+h-r}A${r} ${r} 0 0 1 ${x+w-r} ${y+h}H${x}Z`;
const L={ // letter paths in a w x H box
 B:w=>{const b=160,s=300,c=(H-3*b)/2,m=H/2,r=175,R=w-50;return `M0 0H${R-r}A${r} ${r} 0 0 1 ${R} ${r}V${m-r}A${r} ${r} 0 0 1 ${R-r} ${m}H${w-r}A${r} ${r} 0 0 1 ${w} ${m+r}V${H-r}A${r} ${r} 0 0 1 ${w-r} ${H}H0Z`+rr(s,b,R-s-170,c,c/2)+rr(s,2*b+c,w-s-170,c,c/2)},
 U:w=>{const s=262,r=230,q=70;return `M0 0H${s}V${H-220-q}A${q} ${q} 0 0 0 ${s+q} ${H-220}H${w-s-q}A${q} ${q} 0 0 0 ${w-s} ${H-220-q}V0H${w}V${H-r}A${r} ${r} 0 0 1 ${w-r} ${H}H${r}A${r} ${r} 0 0 1 0 ${H-r}Z`},
 Y:w=>{const s=330,c=w/2;return poly([[0,0],[s,0],[c,H*.33],[w-s,0],[w,0],[c+s/2,H*.62],[c+s/2,H],[c-s/2,H],[c-s/2,H*.62]])},
 W:w=>{const d=250;return poly([[0,0],[d,0],[.31*w,.6*H],[.5*w-105,.1*H],[.5*w+105,.1*H],[.69*w,.6*H],[w-d,0],[w,0],[.82*w,H],[.59*w,H],[.5*w,.58*H],[.41*w,H],[.18*w,H]])},
 H:w=>{const s=285;return poly([[0,0],[s,0],[s,H*.36],[w-s,H*.36],[w-s,0],[w,0],[w,H],[w-s,H],[w-s,H*.64],[s,H*.64],[s,H],[0,H]])},
 E:w=>{const s=330,b=165,g=(H-3*b)/2;return poly([[0,0],[w,0],[w,b],[s,b],[s,b+g],[w*.88,b+g],[w*.88,2*b+g],[s,2*b+g],[s,H-b],[w,H-b],[w,H],[0,H]])},
 N:w=>{const s=265;return poly([[0,0],[s,0],[w-s,H*.6],[w-s,0],[w,0],[w,H],[w-s,H],[s,H*.4],[s,H],[0,H]])},
 T:w=>{const b=250,s=600;return poly([[0,0],[w,0],[w,b],[(w+s)/2,b],[(w+s)/2,H],[(w-s)/2,H],[(w-s)/2,b],[0,b]])}};
// photo: [number, scale, image left within the slide, image top]
const sets=[
 {dir:'1_BUY',word:'BUY',bg:p.beige,ink:p.deep_green,band:p.dark_green,wash:[p.deep_green,.38],
  ph:[[3,1.05,-150,-15],[2,1,-90,225],[4,1.05,-62,15]],
  tx:[['Before how much, ask where.','Two questions that come before the price.',92],['Who wants to live here?','Look at jobs, schools and transport nearby. That demand is what pays your rent.',92],['Who buys it from you next?','Count the units being built nearby. They will compete with yours on the day you sell.',92]],
  end:'Save this for your next viewing.'},
 {dir:'2_WHEN',word:'WHEN',bg:p.dark_green,ink:p.beige,band:p.deep_green,wash:[p.beige,.22],
  ph:[[5,1,20,-90],[7,1.02,-114,255],[6,1.03,-70,-135],[8,1.03,-60,140]],
  tx:[['Know when to buy, and when to sell.','Three signals to read first.',92],['Buy when rents lead.','Rents rising faster than prices? Your yield is improving.',92],['Hold while it pays.','Your net yield still beats your other options. No reason to rush out.',92],['Sell before supply lands.','Many handovers due nearby? Buyers will soon have more choice. Move first.',92]],
  end:'Save this for later.'},
 {dir:'3_NET',word:'NET',bg:p.beige,ink:p.deep_green,band:p.dark_green,wash:[p.deep_green,.38],
  ph:[[1,1.1,-30,-15],[9,1.05,-60,15]],
  tx:[['The ad says <i>7.2%</i>.','Rent of 90,000 on a price of 1,250,000.',108],['You keep <i>5.7%</i>.','After 16,000 a year in running costs, and 50,000 in buying costs.',108],['Always ask for the net.','An example, in AED.',92]],
  calc:[['Yearly rent','90,000'],['Minus running costs','16,000'],['What you keep','74,000'],['Price + buying costs','1,300,000']],end:'Save this before you sign.'}];
const html=o=>{const n=o.word.length,W=n*1080,box=i=>{const x=i?i*1080-52:40,r=i==n-1?W-40:(i+1)*1080-92;return [x,r-x]};
return `<!doctype html><html lang=en><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;500;600"><style>
*{box-sizing:border-box;margin:0}body{width:${W}px;height:1350px;background:${o.bg};color:${o.ink};font-family:Manrope;position:relative;overflow:hidden}div,img,svg.l{position:absolute}
h2{font:400 90px/1.05 Marcellus;letter-spacing:-.015em;text-wrap:balance}h2 i{font:500 .93em/1 Manrope;letter-spacing:-.045em}.t p{font-size:36px;line-height:1.4;margin-top:20px;max-width:800px;text-wrap:pretty}
.stage{left:0;top:0;width:${W}px;height:${BASE}px;overflow:hidden}
.band{left:0;top:${BASE}px;width:${W}px;height:150px;background:${o.band};color:${p.beige}}.k{top:50px;font-size:32px;line-height:1.5}.w{font:400 50px/1 Marcellus;letter-spacing:.16em;color:${p.stone}}.w b{font-weight:400;color:${p.beige}}.s{top:32px;width:430px}.s svg{display:block;width:100%}
.big{font:500 200px/250px Manrope;letter-spacing:-.05em;text-align:center;color:${p.beige}}.r{display:flex;justify-content:space-between;align-items:baseline;position:static;font-size:32px;line-height:1.3;padding:26px 0;border-top:2px solid ${p.stone}}.r b{font-weight:600}</style>
<div class=stage><svg class=l style="left:0;top:0" width=${W} height=${BASE}>${[...o.word].map((c,i)=>{const [x,w]=box(i),f=o.ph[i];return `<g transform="translate(${x} ${TOP})">${f?`<clipPath id=c${i}><path clip-rule=evenodd d="${L[c](w)}"/></clipPath><g clip-path="url(#c${i})"><image href="${im(`bg${f[0]}.jpg`,'jpeg')}" x="${i*1080+f[2]-x}" y="${f[3]-TOP}" width="${1086*f[1]}" height="${1448*f[1]}"/><rect width=${w} height=${H} fill="${o.wash[0]}" opacity="${o.wash[1]}"/></g>`:`<path d="${L[c](w)}" fill="${p.dark_green}"/>`}</g>`}).join('')}</svg>
${o.ph.map(([k,s,x,y],i)=>`<img src="${im(`fg${k==4?'4p':k}.png`,'png')}" style="left:${i*1080+x}px;top:${y}px;width:${1086*s}px;filter:drop-shadow(0 6px 14px rgba(30,28,16,.3))">`).join('')}
${o.calc?(()=>{const [x,w]=box(n-1);return `<div class=big style="left:${x}px;top:${TOP}px;width:${w}px">5.7%</div><div style="left:${x+w/2-255}px;top:${TOP+262}px;width:510px;color:${p.beige}">${o.calc.map(([a,b])=>`<div class=r>${a}<b>${b}</b></div>`).join('')}</div>`})():''}</div>
${o.tx.map(([h,b,z],i)=>`<div class=t style="left:${i*1080+72}px;top:60px;width:930px"><h2 style="font-size:${z}px">${h}</h2><p>${b}</p></div>`).join('')}
<div class=band>${[...o.word].map((_,i)=>`<div class="k ${i==n-1?'':'w'}" style="left:${i*1080+72}px">${i==n-1?o.end:[...o.word].map((c,j)=>j==i?`<b>${c}</b>`:c).join('')}</div><div class=s style="left:${i*1080+1080-72-430}px">${sig}</div>`).join('')}</div>`};
(async()=>{const b=await chromium.launch();await Promise.all(sets.map(async o=>{const n=o.word.length,g=await b.newPage({viewport:{width:n*1080,height:1350},deviceScaleFactor:2});await g.setContent(html(o),{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);
 const d=path.join(__dirname,'letters',o.dir);fs.mkdirSync(d,{recursive:true});for(let i=0;i<n;i++)await g.screenshot({path:path.join(d,`slide_${i+1}.png`),clip:{x:i*1080,y:0,width:1080,height:1350}});}));await b.close()})();
