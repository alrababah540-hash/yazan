// node atelier/boards.js: concept board and before/after sheet for Marsa (out/)
const {chromium}=require('playwright');
const css=`<style>@font-face{font-family:A;src:url(fonts/antic.woff2)}@font-face{font-family:J;src:url(fonts/jost.woff2);font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:2000px;background:#0d1a2b;color:#ecdcc0;font:400 30px/1.4 J;padding:90px}h1{font:400 84px/1.1 A}h2{font:400 50px/1.15 A;margin-bottom:12px}img{display:block;width:100%}</style>`;
const con=[['Written by night','Chosen. Bronze, light and wake on midnight water. The marina itself writes the number, so picture and type cannot be separated.',['out/1080/marsa-2.png','out/1080/marsa-8.png']],
 ['Pearl','Folded sail silk on mother-of-pearl. Elegant but quiet, and it says little about Marsa. Its light mood lives on in the 5.6 slide.',['gen/mb.png']],
 ['Sea chart','Bronze depth lines in midnight lacquer. A beautiful object, but nine of these in a row would lose the lifestyle.',['gen/mc.png']]];
const A=css+`<h1>Marsa: three directions</h1><div style="display:grid;grid-template-columns:2.08fr 1fr 1fr;gap:44px;margin-top:64px">`+con.map(([t,p,i])=>`<div><div style="display:flex;gap:16px;margin-bottom:30px">${i.map(x=>`<div style="flex:1"><img src="${x}"></div>`).join('')}</div><h2>${t}</h2><p>${p}</p></div>`).join('')+'</div>';
const row=(d,k)=>`<div style="display:grid;grid-template-columns:repeat(9,1fr);gap:12px;margin:24px 0 70px">${[1,2,3,4,5,6,7,8,9].slice(0,k).map(n=>`<img src="${d}/marsa-${n}.png">`).join('')}</div>`;
const B=css+`<h2>Before</h2>${row('../merge/out/1080',8)}<h2>After</h2>${row('out/1080',9).replace('70px','0')}`;
(async()=>{const b=await chromium.launch(),fs=require('fs');for(const [n,h] of [['marsa-concepts',A],['marsa-before-after',B]]){const f=__dirname+'/_b.html';fs.writeFileSync(f,'<!doctype html><meta charset=utf-8>'+h);const p=await b.newPage({viewport:{width:2000,height:800},deviceScaleFactor:1.5});await p.goto('file://'+f);await p.screenshot({path:`${__dirname}/out/${n}.jpg`,type:'jpeg',quality:92,fullPage:true});fs.unlinkSync(f)}await b.close()})();
