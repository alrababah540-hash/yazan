const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/cards.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const ids=await p.$$eval('body > div[id]',e=>e.map(x=>x.id));
const meta={};
for(const id of ids){const el=await p.$('#'+id);const dsf=id.startsWith('scr')?2:1;
 if(dsf===2){const p2=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});await p2.goto('file://'+__dirname+'/cards.html');await p2.evaluate(()=>document.fonts.ready);await p2.waitForTimeout(300);
  const e2=await p2.$('#'+id);await e2.screenshot({path:`${__dirname}/cards/${id}.png`,omitBackground:true});
  const bb=await e2.boundingBox();meta[id]=bb;
  if(id==='scr2'){const vb=await p2.$('#scr2 .vb .th');meta.thumb_in_scr2=await vb.boundingBox();meta.scr2_box=bb;}
  await p2.close();}
 else{await el.screenshot({path:`${__dirname}/cards/${id}.png`,omitBackground:true});}
}
require('fs').writeFileSync(__dirname+'/cards/meta.json',JSON.stringify(meta,null,1));await b.close();console.log(ids.length,'cards')})();
