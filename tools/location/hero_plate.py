"""Vertical plate from the 833x500 IMKAN fact-sheet render. The building pixels are only resized; sky is extended
upwards and the water below the quay is continued (the yacht foreground is left out)."""
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1]).astype(np.float32)/255; X0,X1,Y0,Y1=288,640,-180,446; k=1080/(X1-X0); W,H=1080,1920; SS=k
big=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); bl=cv2.GaussianBlur(big,(0,0),2.2); big=np.clip(big+.45*(big-bl),0,1)
x0=int(X0*k); src=big[:,x0:x0+W]; top=int(-Y0*k); out=np.zeros((H,W,3),np.float32)
n=min(src.shape[0],H-top); out[top:top+n]=src[:n]
# sky above: continue the source sky's own vertical gradient, with its own soft cloud texture mirrored
band=src[:int(12*k)].mean((0,1)); m=src[1:top+1][::-1]; m=cv2.GaussianBlur(m,(0,0),60)
y=np.linspace(0,1,top)[:,None,None]; zen=np.array([.60,.44,.30],np.float32)
mask_t=(src[:int(16*k)].std(2)); g=zen*(1-y)+cv2.GaussianBlur(np.repeat(src[:6].mean(0)[None],3,0),(0,0),1)[1][None]*0+band*y
# local colour continuity only from true sky columns (right of the towers), low-passed
col=cv2.GaussianBlur(src[2:8].mean(0)[None],(301,1),90)[0]; g=g*(1-y**3)+col[None]*(y**3); out[:top]=g
rng=np.random.default_rng(3); c=sum(cv2.resize(rng.random((s,s*2)).astype(np.float32),(W,top),interpolation=cv2.INTER_CUBIC)*a for s,a in((4,.5),(9,.3),(19,.2))); c=np.clip((c-.5)*3,0,1)[...,None]*(y*(1-y)*4)*.22; out[:top]=out[:top]*(1-c)+np.array([.86,.84,.92])*c
# water: mirror the real picture about the waterline, rippled and darkened
wl=lambda x:(376-(x/k+X0-280)*(376-352)/(520-280)) # quay/water line in source px
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); w=(np.clip(376-(xx/k+X0-280)*.1,347,376)-Y0)*k; dy=yy-w
r=rng.random((H//3,W//24)).astype(np.float32); r=cv2.resize(cv2.GaussianBlur(r,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC)-.5; amp=np.clip(dy/500,0,1)
mx=xx+r*120*amp; my=w-dy*1.02+r*170*amp; still=out.copy(); bx=slice(int((590-X0)*k),W); still[int((225-Y0)*k):int((300-Y0)*k),bx]=cv2.GaussianBlur(out,(0,0),40)[int((225-Y0)*k):int((300-Y0)*k),bx]
ref=cv2.remap(still,np.clip(mx,0,W-1),np.clip(my,0,H-1),cv2.INTER_LINEAR); ref=cv2.GaussianBlur(ref,(0,0),3.2,sigmaY=5)
ref=ref*(1-np.clip(dy/260,0,1)[...,None]*(1-np.array([.86,.78,.74])))*(.96-.44*np.clip(dy/620,0,1))[...,None]; edge=np.where(xx/k+X0>480,371,382); a=np.clip((yy-(edge-Y0)*k+26)/62,0,1)*(dy>0); a=a[...,None]; out=out*(1-a)+ref*a
cv2.imwrite(sys.argv[2],np.clip(out*255,0,255).astype(np.uint8),[1,94])
