// node merge/render.js: out/1080/*.png and out/2160/*.jpg
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch();const o=__dirname+'/out/';
 await Promise.all([[1,'1080','png'],[2,'2160','jpg']].map(async([k,d,x])=>{fs.mkdirSync(o+d,{recursive:true});
  const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:k});await p.goto('file://'+__dirname+'/slides.html');await p.evaluate(()=>document.fonts.ready);
  if(k==1)console.log(await p.evaluate(()=>[...document.querySelectorAll('.panel')].filter(e=>e.scrollHeight>e.clientHeight+1).map(e=>'OVERFLOW '+e.parentElement.id).join('\n')||'panels fit'));
  for(const s of await p.$$('section')){const id=await s.getAttribute('id'),n=(id[0]=='m'?'marsa-':'fahid-')+id[1];await s.screenshot({path:`${o}${d}/${n}.${x}`,...(x=='jpg'?{type:'jpeg',quality:93}:{})})}}));
 await b.close()})();
