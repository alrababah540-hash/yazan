import subprocess,numpy as np,glob
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-map","0:a:0","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def env(x,n=800): m=len(x)//n; return 20*np.log10(np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-7)
o=load("out2.mp4");print("decoded",len(o)/16000);t=0
for n,s,f in [("5376",.25,147),("5377",.48,209),("5379",.36,133),("5379",5.36,28),("5381",.10,160),("5381",5.88,176),("5383",.42,224)]:
    a=load(glob.glob("/root/.claude/uploads/*/*"+n+"*")[0]);d=f/30
    a=a[int(s*16000):int((s+d)*16000)];b=o[int(t*16000):int((t+d)*16000)];L=min(len(a),len(b));a,b=a[:L],b[:L]
    X=np.fft.rfft(a,2*L);Y=np.fft.rfft(b,2*L);c=np.fft.irfft(Y*np.conj(X));k=int(np.argmax(c));k=k-2*L if k>L else k
    ea,eb=env(a),env(b);sp=ea>-45;miss=(eb[sp]<-40).sum()
    print(n,"out %.2f"%t,"waveform match %.3f"%(c.max()/np.sqrt((a**2).sum()*(b**2).sum())),"offset %.1f ms"%(k/16),"speech blocks missing:",miss,"of",sp.sum());t+=d
