// node atelier/render.js: out/1080/*.png and out/2160/*.jpg
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch();const o=__dirname+'/out/';
 await Promise.all([[1,'1080','png'],[2,'2160','jpg']].map(async([k,d,x])=>{fs.mkdirSync(o+d,{recursive:true});
  const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:k});await p.goto('file://'+__dirname+'/slides.html');await p.evaluate(()=>document.fonts.ready);
  if(k==1)console.log(await p.evaluate(()=>[...document.querySelectorAll('.t')].filter(e=>{const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();return r.top<p.top+50||r.bottom>p.bottom-50||r.right>p.right-30}).map(e=>'EDGE '+e.parentElement.id).join('\n')||'text inside margins'));
  const c={f:0,m:0};for(const s of await p.$$('section')){const id=await s.getAttribute('id'),n=await s.getAttribute('data-file')||(id[0]=='m'?'marsa-':'fahid-')+ ++c[id[0]];await s.screenshot({path:`${o}${d}/${n}.${x}`,...(x=='jpg'?{type:'jpeg',quality:93}:{})})}}));
 await b.close()})();
