const {chromium}=require('playwright');const path=require('path');
(async()=>{const [,,mode,a,b]=process.argv;const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920}});pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto('file://'+path.resolve('index.html'));await pg.evaluate(()=>Promise.all([document.fonts.load('700 40px P','عقار1'),document.fonts.load('500 40px P','عقار1'),document.fonts.ready,...[...document.images].map(i=>i.decode().catch(()=>0))]));
const L=mode=='s'?a.split(',').map(Number):Array.from({length:b-a},(_,i)=>+a+i);
for(const x of L){const t=mode=='s'?x:x/30;await pg.evaluate(t=>renderAt(t),t);await pg.screenshot({omitBackground:true,path:mode=='s'?`s_${x}.png`:`fr/${String(x).padStart(5,'0')}.png`})}
await br.close()})()
