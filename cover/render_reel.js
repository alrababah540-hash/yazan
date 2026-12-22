// node cover/render_reel.js marsa|fahid -> out/<deck>-reel.mp4 (1080x1920, 30 fps, silent)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{execFileSync}=require('child_process');
(async()=>{const k=process.argv[2],N=4,dir=fs.mkdtempSync(path.join(require('os').tmpdir(),k));const b=await chromium.launch();
let total;await Promise.all([...Array(N).keys()].map(async n=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(__dirname,'reel.html')+'#'+k,{waitUntil:'networkidle'});await p.evaluate(()=>Promise.all([document.fonts.load('400 100px B'),document.fonts.load('400 40px P'),document.fonts.load('500 40px P')]));
const T=Math.round(30*await p.evaluate(()=>TOTAL));total=T;
for(let f=n;f<T;f+=N){await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:path.join(dir,String(f).padStart(4,'0')+'.jpg'),type:'jpeg',quality:95})}}));await b.close();
execFileSync('ffmpeg',['-y','-loglevel','error','-framerate','30','-i',path.join(dir,'%04d.jpg'),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',path.join(__dirname,'out',k+'-reel.mp4')]);
fs.rmSync(dir,{recursive:true});console.log(k,total,'frames')})();
