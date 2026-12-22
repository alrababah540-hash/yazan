// Usage: node carousel/render.js  -> carousel/slides/slide-N.jpg (1080x1350 layout at 2x)
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+path.join(__dirname,'carousel.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(let i=1;i<=8;i++)await p.locator('#s'+i).screenshot({path:path.join(__dirname,'slides',`slide-${i}.jpg`),type:'jpeg',quality:93});
await b.close()})();
