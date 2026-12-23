// node atelier/fitwel.js -> out/Fahid-three-stars.pdf, 1080×1350 pages for phones (pictures in out/fitwel/ first, see README)
const {chromium}=require('playwright'),O=__dirname+'/out/Fahid-three-stars.pdf';(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+__dirname+'/fitwel.html');await p.evaluate(()=>document.fonts.ready);
// every block must stay clear of the line below it
console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map((s,i)=>{const w=s.querySelector('.w'),n=s.querySelector('.why')||s.querySelector('.foot');return w?`p${i+1}:${Math.round(n.getBoundingClientRect().top-w.getBoundingClientRect().bottom)}`:''}).join(' ')));
await p.pdf({path:O,width:'1080px',height:'1350px',printBackground:true,tagged:true});await b.close();
require('child_process').execFileSync('python3',['-c',`import sys
from pypdf import PdfReader,PdfWriter
w=PdfWriter(clone_from=sys.argv[1])
for p in w.pages:
  for b in (p.mediabox,p.cropbox):b.lower_left=(0,1.5);b.upper_right=(809,float(p.mediabox.top))
w.write(sys.argv[1])`,O])})()
