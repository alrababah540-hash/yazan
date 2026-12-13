const {chromium}=require('playwright'); const fs=require('fs');
const S='/tmp/claude-0/s/086188888755/scratchpad/';
const map=JSON.parse(fs.readFileSync(S+'blobmap.json','utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const d=JSON.parse(fs.readFileSync(S+(process.env.PROJ||'final/project')+'/deck.json','utf8'));
const links=Object.values(d.faces).map(f=>`<link rel="stylesheet" href="${f.href}">`).join('');
const css=fs.readFileSync(S+(process.env.PROJ||'final/project')+'/deck.css','utf8');
fs.mkdirSync(S+'shots4',{recursive:true});
const ids=process.argv.slice(2).length?process.argv.slice(2):d.order;
for (const id of ids){
let sl=fs.readFileSync(S+(process.env.PROJ||'final/project')+`/slides/${id}.html`,'utf8').replace(/\/_blob\/([0-9a-f]+)/g,(m,k)=>'file://'+S+'img/'+(map[k]||k));
fs.writeFileSync(S+'shots4/_t.html',`<html><head>${links}<style>body{margin:0}section{width:1920px;height:1080px;box-sizing:border-box;position:relative;overflow:hidden}aside{display:none}*{animation:none!important}${css}</style></head><body>${sl}</body></html>`); await p.goto('file://'+S+'shots4/_t.html',{waitUntil:'networkidle'});
await p.waitForTimeout(600); await p.screenshot({path:S+`shots4/${id}.png`});
const over=await p.evaluate(()=>{const s=document.querySelector('section');const r=[];s.querySelectorAll('p,h1,h2,h3,span,td,th,li').forEach(e=>{if(e.closest('aside')||e.closest('svg')||e.closest('.foot'))return;const b=e.getBoundingClientRect();if(!b.width)return;if(b.right>1830||b.bottom>1010)r.push('edge '+e.tagName+' '+e.textContent.slice(0,30)+' '+Math.round(b.right)+','+Math.round(b.bottom));if(e.scrollWidth>e.clientWidth+2&&e.tagName!=='SPAN')r.push('clip '+e.tagName+' '+e.textContent.slice(0,30));});
s.querySelectorAll('.pills').forEach(e=>{if(e.scrollWidth>e.clientWidth+2)r.push('pills overflow')});return r.slice(0,8);});
console.log(id, over.length?over:'ok');}
await b.close();})();
