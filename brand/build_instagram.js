// Profile picture, highlight covers and a preview of the page header. Usage: node build_instagram.js
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');const p=require('./palette.json');
const S=fs.readFileSync(path.join(__dirname,'signature/initial_beige.svg'),'utf8');
const I={ // 48x48 line icons, 2px stroke
 'Off-plan':'<path d="M8 8h32v32H8zM8 24h14M22 8v10M22 30v10M30 24h10M22 24v0"/>',
 'Areas':'<path d="M24 43S10 30 10 20a14 14 0 0 1 28 0c0 10-14 23-14 23z"/><circle cx="24" cy="20" r="5"/>',
 'Costs':'<path d="M11 6h26v36l-4.3-3-4.4 3-4.3-3-4.3 3-4.4-3-4.3 3zM18 16h12M18 23h12M18 30h7"/>',
 'Tours':'<path d="M6 42h36M12 42V7h24v35M30 24v3"/>',
 'Ask':'<path d="M7 9h34v24H23l-9 8v-8H7z"/><path d="M20 18a4 4 0 1 1 5.6 3.7c-1 .5-1.6 1.1-1.6 2.3M24 28v.1"/>'};
const icon=(k,c)=>`<svg viewBox="0 0 48 48" fill="none" stroke="${c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${I[k]}</svg>`;
const bg=k=>k==='Ask'?[p.stone,p.deep_green]:[p.dark_green,p.beige];
const F='<!doctype html><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;500;600"><style>*{box-sizing:border-box;margin:0}body{font-family:Manrope}svg{display:block}.m{display:grid;place-items:center}';
(async()=>{const b=await chromium.launch();
 const shot=async(n,w,h,html,s=1)=>{const g=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});await g.setContent(F+html,{waitUntil:'networkidle'});await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:path.join(__dirname,'instagram',n+'.png')});await g.close()};
 await shot('profile_picture',1080,1080,`.m{height:1080px;background:${p.dark_green}}.m svg{height:620px}</style><div class=m>${S}</div>`);
 for(const k in I){const [a,c]=bg(k);await shot('highlight_'+k.toLowerCase().replace('-','_'),1080,1920,`.m{height:1920px;background:${a}}.m svg{width:360px}</style><div class=m>${icon(k,c)}</div>`)}
 await shot('preview',1080,1000,`body{background:${p.beige};color:${p.deep_green};padding:72px 64px}.r{border-radius:50%}.t{display:flex;gap:48px;align-items:center}.t .m{width:270px;height:270px;background:${p.dark_green};flex:none}.t .m svg{height:155px}h1{font:400 64px/1.15 Marcellus}.t p{font-size:29px;line-height:1.5;margin-top:14px}
 .g{display:grid;grid-template-columns:repeat(5,1fr);margin-top:76px;text-align:center;font-size:27px}.g .m{width:154px;height:154px;margin:0 auto 18px}.g svg{width:74px}
 .z{display:flex;gap:44px;align-items:center;margin-top:84px;border-top:2px solid ${p.stone};padding-top:52px;font-size:27px}.z .m{background:${p.dark_green}}</style>
 <div class=t><div class="m r">${S}</div><div><h1>Think with Saeed</h1><p>Real estate, explained before you buy.<br>By Saeed Hinnawi</p></div></div>
 <div class=g>${Object.keys(I).map(k=>`<div><div class="m r" style="background:${bg(k)[0]}">${icon(k,bg(k)[1])}</div>${k}</div>`).join('')}</div>
 <div class=z>${[150,96,56].map(d=>`<div class="m r" style="width:${d}px;height:${d}px">${S.replace('<svg',`<svg style="height:${d*.574}px"`)}</div>`).join('')}<span>Profile picture, down to comment size</span></div>`,2);
 await b.close()})();
