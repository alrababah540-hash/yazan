// node merge/guides.js [id ...]: places each word, in the brand typeface, on its render. The result is the layout guide sent to Higgsfield.
// crop = [x, y, w, h] in source pixels; tall slides get extra sky above (sky = fraction of the canvas)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const G={
 m1:{img:'m-marina',tall:1,crop:[480,0,1440,1152],word:'Marsa',size:330,x:50,y:1225},
 m2:{img:'m-villa',crop:[355,0,1688,1350],word:'351',size:470,x:520,y:900},
 m3:{img:'m-garden',crop:[300,0,1440,1152],word:'46 km',size:280,x:600,y:985,t:'perspective(1000px) rotateX(58deg)'},
 m4:{img:'m-couple',crop:[0,250,1016,813],word:'350+',size:430,x:800,y:60},
 m5:{img:'m-pool',crop:[480,0,1440,1152],word:'5.6 km',size:320,x:590,y:1000,color:'#1F2937',t:'perspective(1600px) rotateX(42deg)'},
 m6:{img:'m-majlis',crop:[300,0,1350,1080],word:'3',size:560,x:770,y:770},
 m7:{img:'m-theatre',crop:[0,400,2000,1600],word:'6,000',size:560,x:160,y:800},
 m8:{img:'a-096',tall:1,crop:[0,0,1015,1152],word:'Home',size:300,x:330,y:1475},
 f1:{img:'f-beach',tall:1,crop:[640,0,1091,873],word:'Fahid',size:390,x:230,y:1290},
 f2:{img:'f-aerial',crop:[0,0,1066,853],word:'6,000+',size:350,x:100,y:1010},
 f3:{img:'f-boardwalk',crop:[600,0,1440,1152],word:'5 min',color:'#1F2937',size:215,x:655,y:1130,t:'perspective(900px) rotateX(58deg)'},
 f4:{img:'f-park',crop:[330,0,1440,1152],word:'10 km',size:400,x:150,y:900},
 f5:{img:'f-residences',crop:[330,0,1094,875],word:'2028',size:470,x:90,y:60},
 f6:{img:'f-villa',crop:[830,0,1218,975],word:'1st',size:520,x:300,y:840},
 f7:{img:'f-aerial2',crop:[425,0,1005,804],word:'67%',size:420,x:760,y:880},
 f8:{img:'f-villa',tall:1,crop:[0,0,1219,975],word:'Home',size:330,x:60,y:1330},
};
module.exports=G;
if(require.main===module)(async()=>{
 const b=await chromium.launch(),ids=process.argv.slice(2);
 for(const [id,g] of Object.entries(G)){ if(ids.length&&!ids.includes(id))continue;
  const W=g.tall?1440:1800,H=g.tall?1800:1440,p=await b.newPage({viewport:{width:W,height:H}});
  const u=f=>'data:image/jpeg;base64,'+fs.readFileSync(path.join(__dirname,'src',f+'.jpg')).toString('base64');
  const [cx,cy,cw,ch]=g.crop,k=W/cw,ih=Math.round(ch*k),top=H-ih;
  const base=`<style>@font-face{font-family:B;src:url(data:font/woff2;base64,${fs.readFileSync(__dirname+'/fonts/bodoni-moda-latin-opsz-normal.woff2').toString('base64')});font-weight:400 900}
  *{margin:0}body{width:${W}px;height:${H}px;overflow:hidden;position:relative;background:#889}
  .i{position:absolute;left:0;top:${Math.max(top,0)}px;width:${W}px;height:${ih}px;overflow:hidden}.i img{position:absolute;left:${-cx*k}px;top:${-cy*k}px;transform-origin:0 0}
  .s{position:absolute;left:0;top:0;width:${W}px;height:${top+2}px;overflow:hidden}.s img{position:absolute;left:${-cx*k}px;top:0;transform:scaleY(-1);transform-origin:0 ${(top+2)}px;margin-top:0}
  .w{position:absolute;left:${g.x}px;top:${g.y}px;font:600 ${g.size}px/1 B;font-variation-settings:'opsz' 11;color:${g.color||'#E6D5B8'};white-space:nowrap;letter-spacing:.01em;${g.t?`transform:${g.t};transform-origin:50% 0;`:''}}</style>`;
  await p.setContent(base+(top>4?`<div class=s><img class=q src="${u(g.img)}"></div>`:'')+`<div class=i><img class=q src="${u(g.img)}"></div><div class=w>${g.word}</div>`);
  await p.evaluate(async k=>{await document.fonts.ready;for(const i of document.querySelectorAll('.q')){await i.decode();i.style.width=i.naturalWidth*k+'px'}},k);
  if(top>4)await p.evaluate(({k,top,cy})=>{const i=document.querySelector('.s img');i.style.top='0';i.style.transform=`scaleY(${top/(6*k)})`;i.style.transformOrigin='0 0';i.parentElement.style.filter='blur(6px)'},{k,top,cy});
  await p.screenshot({path:path.join(__dirname,'guide',id+'.jpg'),type:'jpeg',quality:94});await p.close();
 } await b.close()})();
