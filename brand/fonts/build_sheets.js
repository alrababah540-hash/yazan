// Renders the font-choice sheets (PNG) from live Google Fonts. Usage: node build_sheets.js
const { chromium } = require('playwright');
const path = require('path');
const AR = 'بيتك الجديد يبدأ من هنا', EN = 'Your next home starts here';
const SUB_AR = 'شقق وفلل للبيع · غرفتين وصالة · 1,250,000 درهم', SUB_EN = 'Apartments & villas · 2 bedrooms · AED 1,250,000';
// [family, headline weight, body weight, size, note]
const sheets = [
 { code:'A', file:'A_arabic_modern', title:'عربي مودرن', sub:'للعناوين والنصوص اليومية', ar:1, f:[
  ['Alexandria',600,300,50,'عريض وواثق'],['IBM Plex Sans Arabic',600,400,54,'مهني ومرتب'],['Readex Pro',600,300,50,'ناعم وواضح'],['Tajawal',700,400,58,'خفيف وبسيط'],
  ['Almarai',700,400,52,'مألوف وسهل القراءة'],['Noto Kufi Arabic',600,400,46,'كوفي رسمي'],['Cairo',700,400,52,'عملي وقوي'],['Zain',700,400,62,'ودود ومدوّر']]},
 { code:'B', file:'B_arabic_elegant', title:'عربي فخم', sub:'للعناوين الكبيرة والاسم', ar:1, f:[
  ['El Messiri',600,400,54,'أنيق وفيه لمسة خط'],['Reem Kufi',600,400,54,'كوفي فني'],['Amiri',700,400,56,'نسخ كلاسيكي'],['Markazi Text',600,400,58,'صحفي راقي'],
  ['Noto Naskh Arabic',600,400,50,'نسخ حديث'],['Aref Ruqaa',700,400,54,'رقعة بخط اليد'],['Lateef',600,400,62,'نسخ خفيف ومنساب'],['Mirza',600,400,62,'ناعم وضيّق']]},
 { code:'C', file:'C_english_serif', title:'إنجليزي فخم', sub:'Serif للعناوين والاسم', f:[
  ['Cormorant Garamond',500,500,60,'رفيع وراقي'],['Playfair Display',500,400,56,'مجلات وفخامة'],['Bodoni Moda',500,400,54,'أزياء وتباين عالي'],['Marcellus',400,400,56,'هادي ومعماري'],
  ['Cinzel',500,400,48,'حروف كبيرة ملكية'],['Instrument Serif',400,400,58,'عصري وضيّق'],['Fraunces',500,400,54,'دافي وله شخصية'],['Gilda Display',400,400,56,'كلاسيكي ناعم']]},
 { code:'D', file:'D_english_sans', title:'إنجليزي مودرن', sub:'Sans للعناوين والنصوص', f:[
  ['Manrope',600,400,54,'نظيف ومهني'],['Outfit',500,300,56,'هندسي وبسيط'],['Jost',500,400,58,'كلاسيكي هندسي'],['Montserrat',600,400,50,'عريض ومعروف'],
  ['Plus Jakarta Sans',600,400,52,'عصري وودود'],['Urbanist',600,400,56,'خفيف وأنيق'],['Tenor Sans',400,400,52,'فخم بدون زوائد'],['Syne',700,400,50,'جريء ومختلف']]},
 { code:'E', file:'E_signature', title:'ستايل السيجنتشر', sub:'اختاروا روح التوقيع، والاسم الحقيقي بنركّبه بعدين', sig:1, f:[
  ['Mrs Saint Delafield',400,400,104],['Herr Von Muellerhoff',400,400,104],['Mr De Haviland',400,400,112],['Monsieur La Doulaise',400,400,72],
  ['WindSong',400,400,66],['Ms Madi',400,400,84],['Kristi',400,400,104],['Whisper',400,400,104],['Pinyon Script',400,400,80],['Homemade Apple',400,400,50]]},
 { code:'F', file:'F_pairs', title:'أزواج جاهزة', sub:'عربي وإنجليزي راكبين مع بعض', pairs:[
  ['Alexandria',600,44,'Outfit',500,46,'مودرن وواثق'],['IBM Plex Sans Arabic',600,48,'Manrope',600,44,'مهني ومرتب'],['El Messiri',600,48,'Marcellus',400,48,'فخم ومعماري'],
  ['Markazi Text',600,60,'Cormorant Garamond',500,56,'راقي وكلاسيكي'],['Tajawal',700,52,'Playfair Display',500,46,'مجلة عقارية'],['Reem Kufi',600,48,'Tenor Sans',400,44,'فني وهادي']]},
];
const UI='IBM Plex Sans Arabic';
const css = `*{box-sizing:border-box;margin:0;font-synthesis:none}
body{width:1080px;height:1350px;background:#fff;color:#141414;font-family:'${UI}';padding:56px 64px 48px;display:flex;flex-direction:column}
header{display:flex;align-items:baseline;gap:20px;padding-bottom:24px;border-bottom:3px solid #141414}
h1{font-size:46px;font-weight:600}header p{font-size:25px;color:#5a5a5a}
main{flex:1;display:grid;min-height:0}
.r{display:grid;grid-template-columns:84px 1fr;align-items:center;border-bottom:1px solid #d4d4d4;min-height:0}
.r:last-child{border-bottom:0}
.c{font:600 34px '${UI}';direction:ltr;text-align:right;padding-left:20px}
.m{display:flex;justify-content:space-between;font-size:21px;color:#5a5a5a;line-height:1.3}
.h{line-height:1.25;white-space:nowrap}.s{font-size:25px;line-height:1.35;color:#333;white-space:nowrap}
.ltr{direction:ltr;text-align:left}
.g{grid-template-columns:1fr 1fr;column-gap:40px}
.g .r{grid-template-columns:1fr;grid-template-rows:auto 1fr;border-bottom:1px solid #d4d4d4;padding:16px 0}
.g .h{text-align:center;align-self:center;direction:ltr;line-height:1.3}
.g .m{color:#5a5a5a;align-items:baseline}.g .m b{font-size:32px;font-weight:600;color:#141414}
.p{display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:center}`;
const row=(s,f,i)=>{const [n,w,b,z,note]=f;
 if(s.sig)return `<div class=r><div class=m><b dir=ltr>${s.code}${i+1}</b><span dir=ltr>${n}</span></div><div class=h style="font:${w} ${z}px '${n}'">Your Name</div></div>`;
 return `<div class=r><div class=c>${s.code}${i+1}</div><div><div class=m><span>${note}</span><span dir=ltr>${n}</span></div><div class="h ${s.ar?'':'ltr'}" style="font-family:'${n}';font-weight:${w};font-size:${z}px">${s.ar?AR:EN}</div><div class="s ${s.ar?'':'ltr'}" style="font-family:'${n}';font-weight:${b}">${s.ar?SUB_AR:SUB_EN}</div></div></div>`};
const pair=(s,p,i)=>`<div class=r><div class=c>${s.code}${i+1}</div><div><div class=m><span>${p[6]}</span><span dir=ltr>${p[0]} + ${p[3]}</span></div><div class=p><div class=h style="font-family:'${p[0]}';font-weight:${p[1]};font-size:${p[2]}px">بيتك يبدأ هنا</div><div class="h ltr" style="font-family:'${p[3]}';font-weight:${p[4]};font-size:${p[5]}px">Find your home</div></div></div></div>`;
(async()=>{const b=await chromium.launch();let bad=0;
 for(const s of sheets){
  const need={};const add=(n,w)=>(need[n]??=new Set()).add(w);[400,600].forEach(w=>add(UI,w));
  (s.f||[]).forEach(f=>{add(f[0],f[1]);add(f[0],f[2])});(s.pairs||[]).forEach(p=>{add(p[0],p[1]);add(p[3],p[4])});
  const links=Object.entries(need).map(([n,w])=>`<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=${n.replace(/ /g,'+')}:wght@${[...w].sort().join(';')}">`).join('');
  const n=(s.f||s.pairs).length;
  const html=`<!doctype html><html dir=rtl lang=ar><meta charset=utf-8>${links}<style>${css}</style><body><header><h1>${s.title}</h1><p>${s.sub}</p></header><main class="${s.sig?'g':''}" style="grid-template-rows:repeat(${s.sig?n/2:n},1fr)">${s.f?s.f.map((f,i)=>row(s,f,i)).join(''):s.pairs.map((p,i)=>pair(s,p,i)).join('')}</main></body></html>`;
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
