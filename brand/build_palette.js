// Renders palette.png. Usage: node build_palette.js
const { chromium } = require('playwright');const path=require('path');const p=require('./palette.json');
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)).join(' ');
const sw=(n,k,fg,use,fl)=>`<div class=w style="background:${p[k]};color:${p[fg]};flex:${fl}"><b>${n}</b><div><i>${p[k]}</i><span>RGB ${rgb(p[k])}</span></div><em>${use}</em></div>`;
const cb=(bg,fg,l,t)=>`<div class=k style="background:${p[bg]};color:${p[fg]}"><b>Your next home</b><span>${l}</span></div>`;
const html=`<!doctype html><html lang=en><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;600"><style>
*{box-sizing:border-box;margin:0;font-style:normal}body{width:1080px;height:1350px;background:${p.ivory};color:${p.brown};font-family:Manrope;display:flex;flex-direction:column}
.w{display:grid;grid-template-columns:1fr 1fr 1fr;align-items:center;padding:0 64px;font-size:25px}.w b{font:400 54px Marcellus}.w i{display:block;font-size:36px;font-weight:600}.w em{text-align:right;line-height:1.4}
.g{display:grid;grid-template-columns:1fr 1fr;height:470px}.k{padding:0 64px;display:flex;flex-direction:column;justify-content:center;gap:10px}.k b{font:400 50px Marcellus;white-space:nowrap}.k span{font-size:24px}
.g .k:first-child{border-top:1px solid ${p.sand}}</style><body>
${sw('Ivory','ivory','brown','Main background',3)}${sw('Sand','sand','brown','Panels, lines',2)}${sw('Terracotta','terracotta','ivory','Accent only',1.3)}${sw('Brown','brown','ivory','Text, dark posts',2)}
<div class=g>${cb('ivory','brown','Brown on ivory: all text')}${cb('brown','sand','Sand on brown: all text')}${cb('sand','brown','Brown on sand: all text')}${cb('terracotta','ivory','Ivory on terracotta: headlines only')}</div></body></html>`;
(async()=>{const b=await chromium.launch(),g=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await g.setContent(html,{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:path.join(__dirname,'palette.png')});await b.close()})();
