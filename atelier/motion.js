// node atelier/motion.js [id…]: puts a slide's own grade, veil and type over vid/<id>.mp4, frame by frame -> out/motion/fahid-N.mp4 (1080×1350, silent, loops on a half-second dissolve)
const {chromium}=require('playwright'),fs=require('fs'),{execFileSync:x}=require('child_process'),path=require('path');
(async()=>{const D=__dirname,b=await chromium.launch(),ids=process.argv.slice(2);fs.mkdirSync(D+'/out/motion',{recursive:true});
 const all=fs.readdirSync(D+'/vid').filter(f=>/^\w+\.mp4$/.test(f)).map(f=>f.slice(0,-4)).filter(i=>!ids.length||ids.includes(i));
 await Promise.all(all.map(async id=>{const w=D+'/vid/'+id;fs.rmSync(w,{recursive:true,force:true});fs.mkdirSync(w);
  x('ffmpeg',['-v','error','-y','-i',w+'.mp4','-vf','scale=1080:-2:flags=lanczos,unsharp=5:5:0.5','-q:v','2',w+'/i%03d.jpg']);
  const n=fs.readdirSync(w).length,p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+D+'/slides.html');await p.evaluate(()=>document.fonts.ready);
  const no=await p.evaluate(id=>{const k=[...document.querySelectorAll('section.f')].findIndex(s=>s.id==id)+1;document.querySelectorAll('section').forEach(s=>s.id==id||s.remove());return k},id);
  const s=await p.$('section');
  for(let i=1;i<=n;i++){const q=String(i).padStart(3,'0');await p.evaluate(async u=>{const m=document.querySelector('section>img');m.src=u;await m.decode()},`vid/${id}/i${q}.jpg`);await s.screenshot({path:`${w}/o${q}.jpg`,type:'jpeg',quality:95})}
  await p.close();const L=n/24,F=.5;
  x('ffmpeg',['-v','error','-y','-framerate','24','-i',w+'/o%03d.jpg','-filter_complex',`[0]split[a][b];[a]trim=start=${F},setpts=PTS-STARTPTS[m];[b]trim=end=${F},setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration=${F}:offset=${(L-2*F).toFixed(3)},format=yuv420p`,'-c:v','libx264','-crf','16','-preset','medium','-r','24','-movflags','+faststart',`${D}/out/motion/fahid-${no}.mp4`]);
  fs.rmSync(w,{recursive:true});console.log(id,'-> fahid-'+no,n,'frames')}));await b.close()})();
