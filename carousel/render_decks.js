// node carousel/render_decks.js stills            -> out/<deck>/<n>.jpg (2160x2700)
// node carousel/render_decks.js video <deck> <n>  -> out/<deck>/<n>.mp4 (1080x1350, 30 fps, 6 s)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{spawn}=require('child_process');
const [mode,deck,n]=process.argv.slice(2),FPS=30,out=d=>{const p=path.join(__dirname,'out',d);fs.mkdirSync(p,{recursive:true});return p};
const open=async(b,d,s)=>{const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:s});await p.goto('file://'+path.join(__dirname,'decks.html')+'?deck='+d,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);return p};
(async()=>{const b=await chromium.launch();
if(mode==='stills')for(const d of['marsa','fahid']){const p=await open(b,d,2);for(let i=0;i<7;i++){await p.evaluate(i=>seek(i,DUR),i);await p.screenshot({path:path.join(out(d),`${d}-${i+1}.jpg`),type:'jpeg',quality:93})}}
else{const p=await open(b,deck,1),N=6*FPS,f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','1','-preset','medium','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',path.join(out(deck),`${deck}-${n}.mp4`)],{stdio:['pipe','inherit','inherit']});
for(let k=0;k<N;k++){await p.evaluate(([i,t])=>seek(i,t),[n-1,6*k/(N-1)]);const s=await p.screenshot({type:'jpeg',quality:96});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})();
