// Two headline + text options shown with the approved signature. Usage: node build_type_options.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('./palette.json');
const v=n=>fs.readFileSync(path.join(__dirname,'signature',n+'.svg'),'utf8');
const O=[{n:1,h:'Marcellus',hw:400,hs:116,ls:'-.01em',t:'Manrope',q:'family=Marcellus&family=Manrope:wght@400;500;600'},
         {n:2,h:'Urbanist',hw:500,hs:118,ls:'-.03em',t:'Urbanist',q:'family=Urbanist:wght@400;500;600'}];
const html=o=>`<!doctype html><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?${o.q}"><style>
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:${p.ivory};color:${p.olive};font-family:'${o.t}';display:grid;grid-template-rows:830px 1fr}
.h{font-family:'${o.h}';font-weight:${o.hw};letter-spacing:${o.ls}}
.a{background:${p.olive};color:${p.ivory};padding:64px 72px;display:flex;flex-direction:column}.a .h{font-size:${o.hs}px;line-height:1.05;margin-top:72px}
.a p{font-size:33px;line-height:1.5;color:${p.sand};margin-top:32px;max-width:800px}.top{font-size:32px}.a .top{margin:0;font-size:36px;color:${p.sand};letter-spacing:0;line-height:1.2}
.s{width:400px;margin:auto 0 0 auto}svg{display:block;width:100%}
.b{padding:48px 72px;display:grid;grid-template-columns:1fr 1fr;gap:0 56px;align-content:space-between}
.b .c{display:flex;flex-direction:column;gap:12px}.k{font-size:24px}.n{font-size:56px;line-height:1.1}.x{font-size:27px;line-height:1.5}
.pr{grid-column:1/-1;border-top:2px solid ${p.sand};padding-top:28px;display:flex;justify-content:space-between;align-items:baseline}.pr .h{font-size:66px;line-height:1.1}.pr span{font-size:28px}</style>
<div class=a><div class="h top">Think with Saeed</div><div class=h>Think before<br>you buy.</div><p>The price is one number. Ask about the service charge, the payment plan and the handover date too.</p><div class=s>${v('signature_ivory')}</div></div>
<div class=b><div class=c><div class=k>Option ${o.n} · Headlines</div><div class="h n">${o.h}</div><div class="h" style="font-size:32px;line-height:1.35;letter-spacing:0">Off-plan, explained<br>Which area suits you?</div></div>
<div class=c><div class=k>Text</div><div class=n style="font-weight:600;letter-spacing:-.02em">${o.t}</div><div class=x>Ask what is included, what is extra, and who pays for it.</div></div>
<div class=pr><div class=h style="font-family:'${o.t}';font-weight:500;letter-spacing:-.03em">AED 1,250,000</div><span>2 bedrooms · 1,140 sq ft</span></div></div>`;
(async()=>{const b=await chromium.launch();for(const o of O){const g=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await g.setContent(html(o),{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);
console.log(o.n,await g.evaluate(()=>[[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+f.weight).join(),document.documentElement.scrollHeight]));
await g.screenshot({path:path.join(__dirname,`type_option_${o.n}.png`)});await g.close()}await b.close()})();
