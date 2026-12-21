"""Arabic VO prep: trim edges, cap internal pauses, gentle tempo lift (rubberband), 48k stereo."""
import numpy as np, subprocess, json, os
R=48000; D=os.path.dirname(os.path.abspath(__file__))
SRC={'A1':'R1','A2':'R2b','A3':'R3b','A4':'R4','A5':'R5b','A6':'R6'}
TEMPO=1.08; MAXP=0.28
def load(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'])
    return np.frombuffer(raw,np.float32).copy()
out={}
os.makedirs(f'{D}/vo_ar',exist_ok=True)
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
    o=f'{D}/vo_ar/{k}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'rubberband=tempo={TEMPO}:formant=preserved,afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse','-ac','2',o],check=True)
    out[k]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o]))
json.dump(out,open(f'{D}/vo_ar/durations.json','w'),indent=1); print(out, 'total %.2f'%sum(out.values()))
