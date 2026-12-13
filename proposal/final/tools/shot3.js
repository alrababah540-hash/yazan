const {chromium}=require('playwright'); const fs=require('fs');
const S='/tmp/claude-0/s/086188888755/scratchpad/';
const map=JSON.parse(fs.readFileSync(S+'blobmap.json','utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const d=JSON.parse(fs.readFileSync(S+'final/project/deck.json','utf8'));
const links=Object.values(d.faces).map(f=>`<link rel="stylesheet" href="${f.href}">`).join('');
const css=fs.readFileSync(S+'final/project/deck.css','utf8');
fs.mkdirSync(S+'shots3',{recursive:true});
for (const id of process.argv.slice(2)){
let sl=fs.readFileSync(S+`final/project/slides/${id}.html`,'utf8').replace(/\/_blob\/([0-9a-f]+)/g,(m,k)=>'file://'+S+'img/'+(map[k]||k));
fs.writeFileSync(S+'shots3/_t.html',`<html><head>${links}<style>body{margin:0}section{width:1920px;height:1080px;box-sizing:border-box;position:relative;overflow:hidden}aside{display:none}*{animation:none!important}${css}</style></head><body>${sl}</body></html>`); await p.goto('file://'+S+'shots3/_t.html',{waitUntil:'networkidle'});
await p.waitForTimeout(800); await p.screenshot({path:S+`shots3/${id}.png`});
const over=await p.evaluate(()=>{const s=document.querySelector('section');const r=[];s.querySelectorAll('*').forEach(e=>{if(e.closest('aside')||e.closest('svg'))return;const b=e.getBoundingClientRect();if(b.width&&(b.right>1921||b.bottom>1081))r.push(e.tagName+'.'+e.className+' '+Math.round(b.right)+','+Math.round(b.bottom));if(e.closest('.foot'))return;if(b.width&&b.bottom>925&&b.bottom<=1081&&!e.closest('.show .ph')&&getComputedStyle(e).position!=='absolute'&&!['IMG'].includes(e.tagName))r.push('past920 '+e.tagName+'.'+e.className+' '+Math.round(b.bottom));if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflow!=='visible')r.push('clip '+e.tagName);});return r.slice(0,8);});
console.log(id, over.length?over:'ok');}
await b.close();})();
