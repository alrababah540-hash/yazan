# python3 atelier/steady.py vid/<id>.mp4[:part] …: locks every frame to the first one, so lettering does not drift and the loop dissolve stays clean. part = only match the top share of the picture (lettering in the sky). Not for scenes that are mostly moving water or cloud
import sys,cv2,numpy as np,subprocess,os;cv2.setNumThreads(1)
for a in sys.argv[1:]:
    f,_,part=a.partition(':')
    c=cv2.VideoCapture(f);F=[]
    while True:
        ok,i=c.read()
        if not ok:break
        F.append(i)
    h,w=F[0].shape[:2];g0=cv2.cvtColor(F[0],cv2.COLOR_BGR2GRAY);S=cv2.ORB_create(2500,fastThreshold=8);K=np.zeros((h,w),np.uint8);K[:int(h*float(part or 1))]=255;k0,d0=S.detectAndCompute(g0,K);m=cv2.BFMatcher(cv2.NORM_HAMMING);P=[]
    for i in F:
        k,d=S.detectAndCompute(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),None)
        q=[a for a,b in m.knnMatch(d,d0,k=2) if a.distance<.75*b.distance]
        M,_=cv2.estimateAffinePartial2D(np.float32([k[a.queryIdx].pt for a in q]),np.float32([k0[a.trainIdx].pt for a in q]),ransacReprojThreshold=1.5);P.append(M)
    if any(M is None or abs(np.hypot(M[0,0],M[0,1])-1)>.04 or abs(M[0,1])>.03 for M in P):print(f,'no reliable match, left as it was');continue
    P=np.array(P);n=len(P);W=[P[max(0,i-3):i+4].mean(0) for i in range(n)]
    p=np.float32([[w*.2,h*.3,1],[w*.8,h*.6,1]]).T;print(f,n,'frames, drift at end px:',np.round((P[-1]@p-p[:2]).T,1).tolist())
    t=f+'.tmp.mp4';o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',t],stdin=subprocess.PIPE)
    for i,M in zip(F,W):o.stdin.write(cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).tobytes())
    o.stdin.close();o.wait();os.replace(t,f)
