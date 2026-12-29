// Signature PNGs, signature board and sample post. Usage: node build_applied.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('./palette.json');
const v=n=>fs.readFileSync(path.join(__dirname,'signature',n+'.svg'),'utf8');
const F='<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;600">';
const base=`*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:Manrope}svg{display:block;width:100%}`;
const board=`${F}<style>${base}body{display:grid;grid-template-rows:600px 360px 390px;background:${p.beige}}.x{display:grid;place-items:center}.two{display:grid;grid-template-columns:1fr 1fr}.av{width:230px;height:230px;border-radius:50%;display:grid;place-items:center}.av svg{height:150px;width:auto}</style>
<div class=x><div style="width:820px">${v('think_with_deep_green')}</div></div>
<div class=two><div class=x style="background:${p.dark_green}"><div style="width:400px">${v('think_with_beige')}</div></div><div class=x style="background:${p.stone}"><div style="width:400px">${v('think_with_deep_green')}</div></div></div>
<div class=x style="grid-auto-flow:column;padding:0 90px"><div class=av style="background:${p.dark_green}">${v('initial_beige')}</div><div class=av style="background:${p.stone}">${v('initial_deep_green')}</div><div class=av style="background:${p.deep_green}">${v('initial_beige')}</div></div>`;
const post=`${F}<style>${base}body{background:${p.dark_green};color:${p.beige};padding:84px;display:flex;flex-direction:column}
h1{font:400 124px/1.06 Marcellus;margin-top:40px;letter-spacing:-.01em}.b{font-size:38px;line-height:1.5;margin-top:44px;max-width:760px}.s{width:520px;margin:auto 0 0 auto}</style>
<h1>Think before<br>you buy.</h1><p class=b>The price is one number. Ask about the service charge, the payment plan and the handover date too.</p><div class=s>${v('think_with_beige')}</div>`;
(async()=>{const b=await chromium.launch();
 for(const [n,h] of [['signature_board',board],['sample_post',post]]){const g=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await g.setContent('<!doctype html>'+h,{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:path.join(__dirname,n+'.png')});await g.close()}
 for(const c of ['signature_deep_green','signature_beige','think_with_deep_green','think_with_beige','initial_deep_green','initial_beige']){const g=await b.newPage({viewport:{width:1500,height:600},deviceScaleFactor:2});await g.setContent(`<style>body{margin:0}svg{display:block;width:1500px}</style>${v(c)}`);await g.locator('svg').screenshot({path:path.join(__dirname,'signature',c+'.png'),omitBackground:true});await g.close()}
 await b.close()})();
