"""Turns a flat signature into cast metal: height from distance to the edge, then a studio reflected in it."""
import subprocess,json,os,io
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,maximum_filter
from fontTools.pens.svgPathPen import SVGPathPen
from parts import *
from comp import svg,bnd
TMP=os.environ.get('TMPD','/tmp/claude-0/s/169535855503/scratchpad/m')
RAMP={'G':[(0,(34,17,4)),(.22,(104,62,14)),(.45,(188,132,42)),(.68,(238,196,104)),(.86,(255,236,176)),(1,(255,253,240))],
'P':[(0,(14,16,20)),(.22,(72,78,88)),(.45,(142,150,160)),(.68,(204,210,217)),(.86,(240,243,246)),(1,(255,255,255))]}
def ramp(k,v):
    x=[a for a,_ in RAMP[k]];c=np.array([b for _,b in RAMP[k]],float)/255;return np.stack([np.interp(v,x,c[:,j]) for j in range(3)],-1)
def masks(it,W,H,fill,name):
    """Antialiased coverage of each part, whole mark centred on W x H."""
    al=[(p,0) for p,*_ in it];b=bnd(al);w=min(W*fill,H*fill*1.02*(b[2]-b[0])/(b[3]-b[1]));J=[]
    for j in range(len(it)):
        s=svg([(q,0 if i==j else 1) for i,(q,_) in enumerate(al)],('#fff','#fff0'),w=w,label='')
        J.append(dict(out=f'{name}{j}.png',w=W,h=H,svg=f'<div style="width:{W}px;height:{H}px;display:flex;align-items:center;justify-content:center;background:#000">{s}</div>'))
    json.dump(J,open(f'{TMP}/{name}.json','w'));subprocess.run(['node','png.js',f'{TMP}/{name}.json',TMP],check=True)
    return [np.asarray(Image.open(f'{TMP}/{name}{j}.png').convert('L')).astype(np.float32)/255 for j in range(len(it))]
def facet(m,s):
    """Normals of a V-cut letter: flat, crisp planes meeting on a ridge."""
    ins=m>.5;d=np.where(ins,edt(ins)-1+np.clip(m,0,1),0).astype(np.float32);h=gf(d,s*.55);gy,gx=np.gradient(h);n=np.stack([-gx,-gy,np.full_like(gx,.75)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def surface(m,soft):
    """Normals of a poured, rounded stroke. Sub-pixel edge distance keeps the rim free of ripples."""
    ins=m>.5;d=np.where(ins,edt(ins)-1+np.clip(m,0,1),0).astype(np.float32);d=gf(d,soft*.8)*ins
    r=maximum_filter(d,int(soft*12)|1);r=gf(r,soft*3)+1e-3;t=np.clip(d/r,0,1)
    h=np.sqrt(np.clip(1-(1-t)**2,0,1))*r*.8+d*.2;w=gf(ins.astype(np.float32),soft)+1e-3;h=gf(h,soft)/np.maximum(w,.35)
    gy,gx=np.gradient(h);n=np.stack([-gx,-gy,np.full_like(gx,.8)],-1);n=np.stack([gf(n[...,k],soft*.7) for k in range(3)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True),t
def shine(n,X,Y,ph=0.):
    """Studio: bright strip boxes and dark flags, seen in the reflection."""
    a=n[...,1]*2.1+n[...,0]*1.1+.28*X-.18*Y+ph;g=lambda c,w:np.exp(-((a-c)/w)**2)
    v=.50+.50*g(-1.0,.55)+.20*g(.30,.30)-.14*g(-.20,.30)-.30*g(1.05,.50)+.22*g(1.8,.30)
    return np.clip(v,0,1)
def prep(n,W,H,fill,cache={}):
    k=(n,W,H,fill)
    if k not in cache:
        cache.clear();s=W/900;r=np.random.default_rng(5);br=gf(r.standard_normal((H,W)).astype(np.float32),(.6,W/70));br/=br.std();P_=[]
        for (p,me,kd),m in zip(V[n],masks(V[n],W,H,fill,n)):
            if kd=='pour':
                g=W/1600*1.5;m=np.clip(g+.5-np.where(m>.5,0,edt(m<=.5)-.5+(.5-np.clip(m,0,.5))),0,1);nn=surface(m,s)[0]
            else: nn=facet(m,s)
            P_.append((m,me,kd,nn))
        cache[k]=(P_,br)
    return cache[k]
def render(n,W,H,fill=.74,ph=0.,reveal=None,clear=False):
    Q,br=prep(n,W,H,fill);Y,X=np.mgrid[0:H,0:W].astype(np.float32);X=X/W*2-1;Y=(Y/H*2-1)*H/W;s=W/1600;R=reveal(X,Y) if reveal else 1
    r=np.random.default_rng(3);l=np.exp(-((X+.1)**2/.9+(Y+.1)**2/.25));B=(.012+.030*l+gf(r.standard_normal((H,W)),.8*s)*.0035)[...,None]*np.array([1,1,1.06]);B=np.clip(B,0,1)
    A=np.zeros((H,W),np.float32)
    if clear: B=B*0
    for m,me,kd,nn in Q:
        a=m*R;v=shine(nn,X,Y,ph)
        if kd=='cut': v=np.clip(v*.92+.030*br+.10*np.exp(-((X*.9+Y*.5-(ph*1.2-.35))/.16)**2),0,1)
        C=ramp(me,v)
        if kd=='pour': halo=np.clip(gf(a,5*s)*2.6,0,1)*A;B=B*(1-.85*halo[...,None])
        if clear: B=B*(1-a[...,None])+C*a[...,None];A=A+a-A*a;continue
        sh=np.roll(gf(a,10*s),(int(12*s),int(6*s)),(0,1));B=B*(1-.6*(sh*(1-a))[...,None]);B=B*(1-a[...,None])+C*a[...,None];A=np.maximum(A,a)
    return np.dstack([np.clip(B/np.maximum(A,1e-3)[...,None],0,1),A]) if clear else np.clip(B,0,1)
def big(n,W,H,ss=2,**k):
    a=render(n,W*ss,H*ss,**k);return a.reshape(H,ss,W,ss,-1).mean((1,3))
def save(a,f,**k): Image.fromarray((a*255+.5).astype(np.uint8)).save(f,**k)
