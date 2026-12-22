// node connect/render_decks.js -> out/1080/*.png (exact Instagram size) and out/2160/*.jpg (high resolution)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const b=await chromium.launch();for(const [s,t] of[[1,'png'],[2,'jpg']]){const o=path.join(__dirname,'out',String(1080*s));fs.mkdirSync(o,{recursive:true});
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:s});await p.goto('file://'+path.join(__dirname,'decks.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(const d of['marsa','fahid'])for(let i=1;i<=7;i++)await p.locator(`#${d}-${i}`).screenshot({path:path.join(o,`${d}-${i}.${t}`),...(t=='jpg'?{type:'jpeg',quality:94}:{})})}await b.close()})();
