// Renders the font-choice sheets (PNG) from live Google Fonts. Usage: node build_sheets.js
const { chromium } = require('playwright');
const path = require('path');
const EN = 'Your next home starts here', SUB_EN = 'Apartments & villas · 2 bedrooms · AED 1,250,000';
// f: [family, headline weight, body weight, size, note]   sets: [signature,size, heading,weight,size, body,weight, note]
const sheets = [
 { code:'C', file:'C_luxury_serif', title:'Luxury serif', sub:'Headlines and name', f:[
  ['Cormorant Garamond',500,500,60,'Fine, refined'],['Playfair Display',500,400,56,'Magazine luxury'],['Bodoni Moda',500,400,54,'Fashion, high contrast'],['Marcellus',400,400,56,'Calm, architectural'],
  ['Cinzel',500,400,48,'All-caps, regal'],['Instrument Serif',400,400,58,'Contemporary, narrow'],['Fraunces',500,400,54,'Warm, characterful'],['Gilda Display',400,400,56,'Soft classic']]},
 { code:'D', file:'D_modern_sans', title:'Modern sans', sub:'Headlines and text', f:[
  ['Manrope',600,400,54,'Clean, professional'],['Outfit',500,300,56,'Simple geometric'],['Jost',500,400,58,'Classic geometric'],['Montserrat',600,400,50,'Wide, familiar'],
  ['Plus Jakarta Sans',600,400,52,'Fresh, friendly'],['Urbanist',600,400,56,'Light, elegant'],['Tenor Sans',400,400,52,'Quiet luxury'],['Syne',700,400,50,'Bold, unusual']]},
 { code:'E', file:'E1_signature', title:'Signature 1', sub:'Saeed Hinnawi · pen signatures', sig:1, f:[
  ['Mrs Saint Delafield',400,400,88],['Herr Von Muellerhoff',400,400,88],['Mr De Haviland',400,400,88],['Monsieur La Doulaise',400,400,62],['WindSong',400,400,50],['Ms Madi',400,400,66],['Kristi',400,400,84],['Whisper',400,400,82],['Pinyon Script',400,400,64],['Homemade Apple',400,400,38]]},
 { code:'E', start:10, file:'E2_signature', title:'Signature 2', sub:'Saeed Hinnawi · handwriting', sig:1, f:[
  ['Allison',400,400,88],['Fuggles',400,400,84],['Waterfall',400,400,76],['Licorice',400,400,72],['Qwigley',400,400,84],['Hurricane',400,400,70],['Square Peg',400,400,84],['Oooh Baby',400,400,56],['Sacramento',400,400,66],['La Belle Aurore',400,400,54]]},
 { code:'H', file:'H_statement', title:'Statement', sub:'Big headlines, reel covers', f:[
  ['Italiana',400,400,62,'Thin, high fashion'],['Forum',400,400,60,'Roman, timeless'],['Bebas Neue',400,400,68,'Tall caps, strong'],['Oswald',500,300,54,'Condensed, direct'],
  ['Unbounded',500,300,42,'Wide, confident'],['Michroma',400,400,40,'Wide, technical'],['Space Grotesk',600,400,54,'Tech, sharp'],['Bricolage Grotesque',600,400,54,'Lively, current']]},
 { code:'G', file:'G_full_sets', title:'Full sets', sub:'Signature + headline + text', sets:[
  ['Herr Von Muellerhoff',60,'Marcellus',400,46,'Manrope',400,'Calm, architectural'],['Whisper',60,'Cormorant Garamond',500,52,'Jost',400,'Refined, classic'],
  ['Mrs Saint Delafield',60,'Playfair Display',500,44,'Montserrat',400,'Magazine luxury'],['Ms Madi',54,'Outfit',500,46,'Outfit',300,'Modern, friendly'],
  ['Mr De Haviland',70,'Tenor Sans',400,44,'Tenor Sans',400,'Quiet luxury'],['Kristi',68,'Bebas Neue',400,58,'Urbanist',400,'Bold, young']]},
];
const UI='Inter';
const css = `*{box-sizing:border-box;margin:0;font-synthesis:none}
body{width:1080px;height:1350px;background:#F7F1E8;color:#604735;font-family:'${UI}';padding:56px 64px 48px;display:flex;flex-direction:column}
header{display:flex;align-items:baseline;gap:20px;padding-bottom:24px;border-bottom:3px solid #604735}
h1{font-size:46px;font-weight:600}header p{font-size:25px;color:#604735}
main{flex:1;display:grid;min-height:0}
.r{display:grid;grid-template-columns:84px 1fr;align-items:center;border-bottom:1px solid #D7C1A3;min-height:0}
.r:last-child{border-bottom:0}
.c{font:600 34px '${UI}';color:#A66B50}
.m{display:flex;justify-content:space-between;font-size:21px;color:#604735;line-height:1.3}
.h{line-height:1.25;white-space:nowrap}.s{font-size:25px;line-height:1.35;color:#604735;white-space:nowrap}
.ltr{direction:ltr;text-align:left}
.g{grid-template-columns:1fr 1fr;column-gap:40px}
.g .r{grid-template-columns:1fr;grid-template-rows:auto 1fr;border-bottom:1px solid #D7C1A3;padding:16px 0}
.g .h{text-align:center;align-self:center;direction:ltr;line-height:1.3}
.g .m{color:#604735;align-items:baseline}.g .m b{font-size:32px;font-weight:600;color:#A66B50}
.p{display:grid;grid-template-columns:1fr 330px;gap:28px;align-items:center}.sg{text-align:center;white-space:nowrap;line-height:1.25}`;
const row=(s,f,i)=>{const [n,w,b,z,note]=f;
 if(s.sig)return `<div class=r><div class=m><b>${s.code}${i+1+(s.start||0)}</b><span>${n}</span></div><div class=h style="font:${w} ${z}px '${n}'">Saeed Hinnawi</div></div>`;
 return `<div class=r><div class=c>${s.code}${i+1}</div><div><div class=m><span>${n}</span><span>${note}</span></div><div class=h style="font-family:'${n}';font-weight:${w};font-size:${z}px">${EN}</div><div class=s style="font-family:'${n}';font-weight:${b}">${SUB_EN}</div></div></div>`};
const pair=(s,p,i)=>`<div class=r><div class=c>${s.code}${i+1}</div><div><div class=m><span>${[...new Set([p[0],p[2],p[5]])].join(' + ')}</span><span>${p[7]}</span></div><div class=p><div><div class=h style="font-family:'${p[2]}';font-weight:${p[3]};font-size:${p[4]}px">Find your next home</div><div class=s style="font-family:'${p[5]}';font-weight:${p[6]};font-size:23px">2 bedrooms · AED 1,250,000</div></div><div class="h sg" style="font-family:'${p[0]}';font-size:${p[1]}px">Saeed Hinnawi</div></div></div></div>`;
(async()=>{const b=await chromium.launch();let bad=0;
 for(const s of sheets){
  const need={};const add=(n,w)=>(need[n]??=new Set()).add(w);[400,600].forEach(w=>add(UI,w));
  (s.f||[]).forEach(f=>{add(f[0],f[1]);add(f[0],f[2])});(s.sets||[]).forEach(p=>{add(p[0],400);add(p[2],p[3]);add(p[5],p[6])});
  const links=Object.entries(need).map(([n,w])=>`<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=${n.replace(/ /g,'+')}:wght@${[...w].sort().join(';')}">`).join('');
  const n=(s.f||s.sets).length;
  const html=`<!doctype html><html lang=en><meta charset=utf-8>${links}<style>${css}</style><body><header><h1>${s.title}</h1><p>${s.sub}</p></header><main class="${s.sig?'g':''}" style="grid-template-rows:repeat(${s.sig?n/2:n},1fr)">${s.f?s.f.map((f,i)=>row(s,f,i)).join(''):s.sets.map((p,i)=>pair(s,p,i)).join('')}</main></body></html>`;
  const pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
  await pg.setContent(html,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
  const rep=await pg.evaluate(({need,ar})=>{const out=[];
   for(const [n,ws] of need)for(const w of ws){const t=[...document.fonts].filter(f=>f.family.replace(/"/g,'')===n&&f.status==='loaded'&&(f.weight==w||f.weight.includes(' ')));if(!t.length)out.push('NOT LOADED '+n+' '+w)}
   document.querySelectorAll('.h,.s').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)out.push('OVERFLOW '+e.style.fontFamily+' '+e.scrollWidth+'>'+e.clientWidth)});
   document.querySelectorAll('.r').forEach(e=>{if(e.scrollHeight>e.clientHeight+2)out.push('TALL '+e.innerText.slice(0,30)+e.scrollHeight+'>'+e.clientHeight)});
   return out},{need:Object.entries(need).map(([a,x])=>[a,[...x]]),ar:s.ar});
  console.log(s.code,rep.length?rep:'ok');bad+=rep.length;
  await pg.screenshot({path:path.join(__dirname,s.file+'.png')});await pg.close()}
 await b.close();process.exit(bad?1:0)})();
