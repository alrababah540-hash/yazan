# Builds the voice track straight from the original clips, sample-exact, and checks nothing was lost.
import subprocess,numpy as np,glob,wave
SR=48000;U="/root/.claude/uploads/*/*"
def ff(args,inp=None): return subprocess.run(["ffmpeg","-v","error",*args],input=inp,capture_output=True,check=True).stdout
def load(f): return np.frombuffer(ff(["-i",f,"-map","0:a:0","-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32)
def env(x,n): m=len(x)//n; return 20*np.log10(np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-7)
segs=[("5376",.25,147),("5377",.48,209),("5379",.36,133),("5379",5.36,28),("5381",.10,160),("5381",5.88,176),("5383",.42,224)]
src={n:load(glob.glob(U+n+"*")[0]) for n in {s[0] for s in segs}}
# where speech starts/stops in each original; and what the edit leaves out
n10=SR//100
for n in sorted(src):
    e=env(src[n],n10); floor=np.percentile(e,8); th=max(floor+12,-48); on=e>th
    runs=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j:j+12].any(): j+=1
            if j-i>=6: runs.append((i/100,j/100))
            i=j
        else: i+=1
    keep=[(s,s+f/30) for m,s,f in segs if m==n]
    lost=[k/100 for k in range(len(on)) if on[k] and not any(a<=k/100<b for a,b in keep)]
    print(n,"threshold %.0f dB"%th,"speech",[(round(a,2),round(b,2)) for a,b in runs],"kept",[(round(a,2),round(b,2)) for a,b in keep],"| loud 10ms blocks outside kept:",[round(x,2) for x in lost][:30])
parts=[]
for n,s,f in segs:
    L=round(f*SR/30);a=src[n][round(s*SR):round(s*SR)+L].astype(np.float64);a=np.pad(a,(0,L-len(a)))
    e=env(a,n10);lv=10*np.log10(np.mean(10**(e[e>-42]/10)));a=a*10**((-24-lv)/20)
    k=int(.012*SR);a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);parts.append(a)
x=np.concatenate(parts).astype(np.float32); print("voice samples",len(x)/SR)
st=np.repeat(x[:,None],2,1).tobytes(); I=["-f","f32le","-ar","48000","-ac","2","-i","-"]; O=["-f","f32le","-ar","48000","-ac","2","-"]
c=np.frombuffer(ff([*I,"-af","highpass=f=70,acompressor=threshold=-20dB:ratio=1.6:attack=12:release=180",*O],st),np.float32); print("after comp",len(c)/2/SR)
m=subprocess.run(["ffmpeg","-hide_banner",*I,"-af","ebur128","-f","null","-"],input=c.tobytes(),capture_output=True,text=False).stderr.decode()
I0=float([l for l in m.split("\n") if "I:" in l][-1].split()[1]); g=-14-I0; print("gain",g)
y=np.frombuffer(ff([*I,"-af",f"volume={g}dB,aresample=192000,alimiter=limit=0.8:level=false:attack=3:release=60,aresample=48000",*O],c.tobytes()),np.float32)
print("final samples",len(y)/2/SR); assert abs(len(y)/2/SR-35.9)<.02
w=wave.open("voice.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes());w.close()
