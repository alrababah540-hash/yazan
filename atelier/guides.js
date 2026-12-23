// node atelier/guides.js [id ...]: layout guides (1440x1800). Real renders come from ../merge/src; numbers are set in the project's own typeface.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
// p: [render, crop x, crop width, top offset on canvas, crop y]; bg: css; w: [text, size, x (centre), y (centre), colour, rotate]
const G={
 f1:{p:['f-aerial2',425,1005,0],bg:'#10263a',w:['Fahid',610,720,1420,'#7fb9b4']},
 f2:{bg:'#2c3a24',w:['11',1900,720,860,'#7fb3a8']},
 f3:{bg:'linear-gradient(168deg,#8fb8b2 0 24%,#f6f1e6 27%,#e2d3b8 34%)',w:['4.6',980,720,930,'#c3ae8c']},
 f4:{p:['f-aerial',0,1066,648],bg:'linear-gradient(#e9e2d3,#b9c4c0 36%)',w:['2.7',760,720,360,'#f7f2e7'],behind:1},
 f5:{bg:'#ddd0b8',w:['6,000+',560,800,880,'#f3ecdd',-90]},
 f6:{bg:'#4c6353',w:['5',1900,740,860,'#d9c9a8']},
 f7:{bg:'linear-gradient(#ece3d2 0 70%,#3e4f33 70%)',w:['30%',760,720,900,'#d4c6ad']},
 f8:{p:['f-villa',0,1219,648],bg:'#8fa3bd'},
 m1:{p:['m-couple',0,1016,167],bg:'#3a3d42',w:['MARSA',415,720,430,'#c9a56b'],behind:0},
 m2:{bg:'#0d1f33',w:['350+',560,720,820,'#e9dcc2']},
 m3:{bg:'#12304a',w:['8',2150,740,880,'#eaf0f2']},
 m4:{bg:'linear-gradient(#d9d8d6 0 40%,#efe9e1 41%,#cfc6ba)',w:['5.6',880,720,850,'#a9824f']},
 m5:{bg:'linear-gradient(#0b1626 0 68%,#13263c 68%)',w:['100',800,720,850,'#b98d52']},
 m6:{p:['a-096',0,1015,640],bg:'#28476f',w:['351',820,650,560,'#b08a55']},
 m8:{p:['m-garden',560,922,0],bg:'#223'},
 fb:{bg:'#efe8da',w:['11',1500,720,900,'#4a553a']},
 fc:{p:['f-residences',330,700,0],bg:'#457',w:['4.6',900,720,1000,'#ffffff88']},
 mb:{bg:'#e9e6e1',w:['350+',560,720,900,'#ffffff']},
 mc:{bg:'#0e1c2e',w:['8',1700,720,900,'#b98d52']},
 // Fahid, the island itself: Aldar island renders. w[6]: css transform, for lettering that lies on the ground or water
 fiA:{p:['f-aerial',0,1066,648],bg:'linear-gradient(#5d6f86,#b9c4c0 36%)',w:['Fahid',560,720,445,'#e6d5b8'],behind:1},
 fiB:{p:['f-beach',500,1000,543],bg:'#d9dcdf',w:['11',620,760,1440,'#f3ecdd',0,'perspective(2600px) rotateX(24deg)']},
 fiC:{p:['i-kayak',310,1138,0],bg:'#fff',w:['Now',540,740,330,'#e6d5b8']},
 fiD:{p:['f-boardwalk',1000,922,0],bg:'#fff',w:['3',1150,560,560,'#e6d5b8']},
 fiE:{p:['f-park',560,922,0],bg:'#fff',w:['250',600,700,1420,'#f6ecd8',0,'perspective(1700px) rotateX(44deg)']},
 fiF:{p:['f-residences',150,700,0],bg:'#fff',w:['5',1050,720,520,'#ffffff']},
 fiG:{bg:'#5b6a45',w:['10',1180,720,830,'#d9c9a8']},
 fiH:{p:['i-plan',400,1138,0],bg:'#fff',w:['12',520,1090,1250,'#e6d5b8']},
 // Fahid, wellness and vision
 fwA:{p:['i-plan',400,1138,0],bg:'#fff',w:[`<svg viewBox="0 0 1440 1800" style="width:1440px;height:1800px;fill:#e6d5b8;display:block"><path transform="translate(1290 890)" d="M0,-125 31,-42 119,-39 49,16 73,101 0,52 -73,101 -49,16 -119,-39 -31,-42Z"/><path transform="translate(1120 1115)" d="M0,-125 31,-42 119,-39 49,16 73,101 0,52 -73,101 -49,16 -119,-39 -31,-42Z"/><path transform="translate(935 1340)" d="M0,-125 31,-42 119,-39 49,16 73,101 0,52 -73,101 -49,16 -119,-39 -31,-42Z"/></svg>`,100,720,900,'#e6d5b8']},
 fwB:{bg:'#47584a',w:['60%',720,720,800,'#f3ecdd']},
 fwC:{p:['f-beach',500,1000,543],bg:'#8b9cb4',w:['Vision',500,720,470,'#e6d5b8']},
 fwD:{p:['f-boardwalk',1000,922,0],bg:'#fff',w:['7,000',540,740,500,'#e6d5b8']},
 fwE:{bg:'#7d8c7c',w:['13%',800,720,780,'#f3ecdd']},
 fwF:{bg:'#d5c4a6',w:['Platinum',350,720,760,'#f4f4f2']},
 fwG:{bg:'#cdbda2',w:['Firs&zwnj;t',640,720,760,'#f6efe1']},
 fwH:{bg:'linear-gradient(#a58f74 0px 110px,#5b6675 110px 380px,#a58f74 380px 416px,#dccaa9 416px 686px,#a58f74 686px 722px,#7d8c7c 722px 992px,#a58f74 992px 1028px,#ece2d0 1028px 1298px,#a58f74 1298px)',w:['<div style="height:306px;line-height:306px;text-align:center;color:#e6d5b8">Evie Richards</div><div style="height:306px;line-height:306px;text-align:center;color:#374151">Kino MacGregor</div><div style="height:306px;line-height:306px;text-align:center;color:#e6d5b8">Gisela Pulido</div><div style="height:306px;line-height:306px;text-align:center;color:#374151">S&zwnj;teve Harvey</div>',168,720,704,'#e6d5b8']},
 fwV:{W:3200,p:['f-beach',0,2048,436],bg:'linear-gradient(#6f86ad,#8fa3c4 436px)',w:['<div style="display:flex"><div style="width:1500px;text-align:right">Vis</div><div style="width:1500px">ion</div></div>',800,1600,428,'#e6d5b8']},
 fwP:{bg:'#66745c',w:['7,000',560,720,640,'#e6d5b8']},
 // Fahid on the Fahid Beach Terraces brochure renders
 fA:{p:['b-shore',850,1500,434],bg:'#8fa3bd',w:['Fahid',600,720,500,'#e6d5b8']},
 fB:{p:['b-tower',1750,1500,436],bg:'#a9c6e2',w:['6',1130,390,740,'#e6d5b8']},
 fC:{p:['b-living',900,1138,0],bg:'#fff',w:['5',900,1030,410,'#e6d5b8']},
 fD:{p:['b-spa',389,1134,0],bg:'#fff',w:['Salt',560,720,590,'#e6d5b8']},
 // Marsa on the renders supplied by the client, lettering in brand Sand
 mA:{p:['u-marina',700,1050,246],bg:'#4b6d92',w:['MARSA',415,720,690,'#e6d5b8']},
 mB:{p:['u-beach',110,1218,474],bg:'#4c6480',w:['5.6',900,720,500,'#e6d5b8']},
 mC:{p:['u-pool',609,1015,202],bg:'#27303f',w:['After dark',290,720,1000,'#e6d5b8']},
 mD:{p:['u-garden',946,1182,174],bg:'#1c3f86',w:['351',760,690,390,'#e6d5b8']},
 mE:{p:['u-promenade',477,1113,136],bg:'#5f97d0',w:['8',1130,850,470,'#e6d5b8']},
};
module.exports=G;
if(require.main===module)(async()=>{const b=await chromium.launch(),ids=process.argv.slice(2),f=n=>'data:font/woff2;base64,'+fs.readFileSync(path.join(__dirname,'fonts',n)).toString('base64');
 await Promise.all(Object.entries(G).filter(([k])=>!ids.length||ids.includes(k)).map(async([k,g])=>{
  const pg=await b.newPage({viewport:{width:g.W||1440,height:1800}});let img='';
  if(g.p){const [n,x,w,top]=g.p,s=(g.W||1440)/w;img=`<div style="position:absolute;left:0;top:${top}px;width:${g.W||1440}px;height:${1800-top}px;overflow:hidden"><img data-s=${s} style="position:absolute;top:0;left:${-x*s}px" src="data:image/jpeg;base64,${fs.readFileSync(path.join(__dirname,'../merge/src',n+'.jpg')).toString('base64')}"></div>`}
  const word=g.w?`<div style="position:absolute;left:${g.w[2]}px;top:${g.w[3]}px;transform:translate(-50%,-50%) rotate(${g.w[5]||0}deg) ${g.w[6]||''};font:${g.w[1]}px/1 T;color:${g.w[4]};white-space:nowrap">${g.w[0]}</div>`:'';
  await pg.setContent(`<style>@font-face{font-family:T;src:url(${f(k[0]=='f'?'viaoda.woff2':'antic.woff2')})}*{margin:0}body{width:${g.W||1440}px;height:1800px;overflow:hidden;position:relative;background:${g.bg}}</style>`+(g.behind?word+img:img+word));
  await pg.evaluate(async()=>{await document.fonts.ready;for(const i of document.images){await i.decode();i.style.width=i.naturalWidth*i.dataset.s+'px'}});
  await pg.screenshot({path:path.join(__dirname,'guide',k+'.jpg'),type:'jpeg',quality:93});await pg.close()}));await b.close()})();
