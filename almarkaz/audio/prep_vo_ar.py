"""Arabic VO prep: trim edges, cap internal pauses, gentle tempo lift (rubberband), 48k stereo."""
import numpy as np, subprocess, json, os
R=48000; D=os.path.dirname(os.path.abspath(__file__))
import sys
V3=len(sys.argv)>1 and sys.argv[1]=='v3'
SRC={'A1':'R1','A2':'R2b','A3':'R3b','A4':'R4','A5':'R5b','A6':'R6'}
TEMPO=1.08; MAXP=0.28; OUT='vo_ar'
if V3:  # v3 final cut: tighter lines, per-tower Seed lines, CTA
    SRC={'A1':'R1','A2':'V2','A3':'V3','A4':'V4','A5b':'V5b','A5c':'V5c','A6':'R6'}
    TEMPO=1.2; MAXP=0.22; OUT='vo_ar3'
def load(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'])
    return np.frombuffer(raw,np.float32).copy()
out={}
os.makedirs(f'{D}/{OUT}',exist_ok=True)
for k,s in SRC.items():
    x=load(f'{D}/vo_ar_raw/{s}.mp3'); hop=480
    e=np.array([np.sqrt((x[j:j+hop]**2).mean()) for j in range(0,len(x)-hop+1,hop)]); v=e>e.max()*0.035
    idx=np.where(v)[0]; st=max(idx[0]-3,0); en=min(idx[-1]+8,len(v))
    keep=[];run=[]
    for f in range(st,en):
        if v[f]:
            if run: keep+=run[:int(MAXP*100)//2]+run[-(int(MAXP*100)-int(MAXP*100)//2):] if len(run)>MAXP*100 else run; run=[]
            keep.append(f)
        else: run.append(f)
    keep+=run[:8]
    y=np.concatenate([x[f*hop:(f+1)*hop] for f in keep])
    tmp=f'/tmp/claude-0/s/493321386443/scratchpad/{k}_c.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i','-',tmp],input=y.tobytes(),check=True)
    o=f'{D}/{OUT}/{k}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'rubberband=tempo={TEMPO}:formant=preserved,afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse','-ac','2',o],check=True)
    out[k]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o]))
json.dump(out,open(f'{D}/{OUT}/durations.json','w'),indent=1); print(out, 'total %.2f'%sum(out.values()))

if V3:  # split A6 at its 2nd pause: "three projects, one destination" | "the question..."
    x=load(f'{D}/{OUT}/A6.wav'); hop=480
    e=np.array([np.sqrt((x[j:j+hop]**2).mean()) for j in range(0,len(x)-hop+1,hop)]); v=e>e.max()*0.035
    gaps=[];run=0
    for i,b in enumerate(v):
        if not b: run+=1
        else:
            if run>=15: gaps.append((i-run,i))
            run=0
    a,b=gaps[1]; cut=(a+b)//2*hop
    for k,(s0,s1) in {'A6a':(0,cut),'A6b':(cut,len(x))}.items():
        y=x[s0:s1]; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i','-','-af','afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse','-ac','2',f'{D}/{OUT}/{k}.wav'],input=y.tobytes(),check=True)
        out[k]=len(y)/R
    json.dump(out,open(f'{D}/{OUT}/durations.json','w'),indent=1); print('split',{k:round(out[k],2) for k in ('A6a','A6b')})
