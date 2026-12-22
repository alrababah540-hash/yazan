import cv2,numpy as np,sys,os
from concurrent.futures import ProcessPoolExecutor
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')  # reads src/<name>.jpg, writes cut/<name>.png
# name: seeds (sky boxes, fractions x0 y0 x1 y1), horizon (all foreground below), tol, cloud boxes (treat bright blobs as sky), keep boxes (force foreground)
C={
'a-189':dict(seed=[(.25,.02,.8,.17),(.2,.1,.24,.2)],hor=.45,tol=18,cloud=[(.18,0,.82,.2)],keep=[]),
'a-200':dict(seed=[(.2,.02,.72,.18),(.0,.3,.02,.31)],hor=.62,tol=16,cloud=[(.18,0,.76,.2)],keep=[(.235,.21,.8,.6)]),
'm-couple':dict(seed=[(.3,.01,.98,.1),(.55,.12,.98,.28)],hor=.40,tol=17,cloud=[(.42,0,1,.3),(0,.1,.12,.27)],keep=[(.08,.36,.5,.9)]),
'm-pool':dict(seed=[(.4,.02,.98,.2),(.25,.2,.6,.33)],hor=.62,tol=20,cloud=[(.17,.12,.93,.46),(.35,0,1,.4)],keep=[]),
'm-marina':dict(seed=[(.02,.02,.98,.2),(.02,.2,.7,.27)],hor=.395,tol=20,cloud=[(0,0,1,.24),(0,.2,.18,.36),(.3,.2,.76,.28)],keep=[(.78,.32,.98,.5)]),
'm-majlis':dict(seed=[(.2,.02,.6,.12),(.2,.02,.35,.25),(.47,.30,.6,.335)],hor=.43,tol=20,cloud=[(.40,.26,.66,.39)],keep=[]),
'm-theatre':dict(seed=[(.02,.02,.98,.26),(.02,.3,.14,.42),(.88,.3,.98,.38)],hor=.47,tol=15,cloud=[(0,0,1,.27),(0,.2,.15,.44),(.86,.2,1,.4)],keep=[]),
'm-garden':dict(seed=[(.25,.02,.85,.25),(.3,.25,.85,.38)],hor=.47,tol=15,cloud=[(.25,0,.85,.38)],keep=[]),
'f-villa':dict(seed=[(.02,.02,.4,.5),(.58,.02,.7,.2)],hor=.66,tol=20,cloud=[(0,0,.4,.6),(.55,0,.98,.17)],keep=[]),
'f-boardwalk':dict(seed=[(.55,.35,.98,.5),(.8,.05,.98,.3)],hor=.63,tol=24,cloud=[(.56,.2,1,.56),(.76,0,1,.5),(.35,.18,.56,.4),(.6,.05,.66,.13)],keep=[]),
'f-residences':dict(seed=[(.02,.02,.72,.25),(.3,.3,.5,.5)],hor=.575,tol=24,cloud=[(0,0,.55,.56)],keep=[]),
}
POLY={
'a-189':[[(425,284),(430,272),(818,270),(838,247),(1353,247),(1356,268),(1580,268),(1580,240),(1626,226),(1626,640),(470,640),(470,370)]],
'm-marina':[[(1267,456),(1290,406),(1301,394),(1303,403),(1318,361),(1330,338),(1331,372),(1325,420),(1328,434),(1343,409),(1358,379),(1368,367),(1370,374),(1387,352),(1384,395),(1382,425),(1384,456)],[(1476,358),(1510,357),(1510,456),(1476,456)],[(1500,372),(1525,334),(1560,328),(1590,340),(1606,380),(1612,410),(1600,452),(1660,470),(1676,445),(1702,418),(1700,400),(1670,404),(1660,372),(1668,345),(1662,326),(1664,312),(1715,297),(1753,293),(1765,335),(1782,378),(1800,420),(1850,452),(1884,505),(1893,560),(1893,700),(1470,700),(1470,470),(1500,440)]],
'f-villa':[[(1462,380),(1500,356),(1560,322),(1620,284),(1700,232),(1790,182),(1850,164),(1930,155),(2005,153),(2048,132),(2048,640),(1366,590),(1366,548),(1412,508),(1482,478),(1560,440),(1530,437),(1464,425)]],
'f-residences':[[(1368,0),(1343,40),(1336,65),(1347,83),(1397,108),(1402,140),(1387,165),(1397,185),(1373,212),(1368,236),(1338,260),(1343,274),(1400,292),(1400,660),(1750,660),(1750,0)],[(985,378),(1057,312),(1087,282),(1100,278),(1210,280),(1225,274),(1340,276),(1400,292),(1400,660),(985,660)]],
'a-200':[[(427,285),(437,270),(470,261),(600,260),(880,259),(920,244),(980,232),(1480,232),(1558,239),(1580,262),(1563,285),(1503,318),(1503,740),(502,740),(502,365),(470,330)]],
'm-theatre':[[(.8*x,.8*y) for x,y in [(325,870),(335,825),(450,805),(620,790),(770,750),(810,650),(840,600),(960,575),(1080,600),(1130,632),(1165,650),(1150,710),(1250,715),(1420,730),(1510,765),(1560,805),(1660,812),(1705,820),(1700,880),(1665,950),(1600,1000),(420,1000),(345,930)]]],
'm-couple':[[(0,347),(120,357),(170,377),(300,432),(300,520),(0,520)],[(428,402),(480,397),(735,417),(755,450),(755,520),(380,520),(424,430)],[(793,392),(880,363),(1016,367),(1016,520),(793,520)]],
}
HOLES={'m-majlis':[(75,365),(85,330),(200,310),(330,325),(470,350),(600,365),(650,325),(700,290),(800,232),(900,188),(1000,147),(1100,120),(1200,102),(1400,72),(1600,70),(1750,80),(1850,110),(1875,140),(1850,180),(1750,215),(1600,260),(1560,300),(1590,370),(1560,440),(1470,520),(1400,600),(1360,500),(1280,360),(1200,310),(1050,290),(900,310),(800,350),(700,430),(600,460),(450,520),(300,640),(100,520)]}
BLUE={'f-boardwalk':[(.25,0,.8,.3)],'a-200':[(0,0,.2,.35),(.72,0,1,.35)],'m-garden':[(0,0,.28,.3),(.85,0,1,.3)],'m-majlis':[(0,0,1,.3),(.84,.05,1,.3)]}
def pm(ps,H,W):
    m=np.zeros((H,W),np.uint8)
    for q in ps: cv2.fillPoly(m,[np.array(q,np.int32)],1)
    return m>0
def blurn(v,m,s):
    k=cv2.GaussianBlur(m,(0,0),s)+1e-6
    return cv2.GaussianBlur(v*m[...,None],(0,0),s)/k[...,None],k
def run(n):
    c=C[n]; im=cv2.imread(S+f'src/{n}.jpg'); 
    if im.shape[1]>1900 and n=='m-theatre': im=cv2.resize(im,(1600,1600),interpolation=cv2.INTER_AREA)
    H,W=im.shape[:2]; I=im.astype(np.float32); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); y=yy/H*2-1; x=xx/W*2-1
    A=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y,y**3,x*y*y,x*x*y],-1)
    box=lambda bs:sum([((xx>=b[0]*W)&(xx<b[2]*W)&(yy>=b[1]*H)&(yy<b[3]*H)) for b in bs],np.zeros((H,W),bool))>0
    m=box(c['seed']); top=yy<c['hor']*H; cl=box(c['cloud'])
    for i in range(7):
        idx=np.flatnonzero(m.ravel()); idx=idx[::max(1,len(idx)//40000)]
        co=np.linalg.lstsq(A.reshape(-1,9)[idx][:,:3 if i<2 else (6 if i<4 else 9)],lab.reshape(-1,3)[idx],rcond=None)[0]
        fit=A[...,:co.shape[0]]@co; dl=lab-fit; dist=np.sqrt((dl[...,0]*.6)**2+(dl[...,1]*1.5)**2+(dl[...,2]*1.5)**2)
        m=(dist<c['tol'])&top
    bright=cl&top&(dl[...,0]>-10)                     # clouds
    sky=m|bright
    if n in BLUE: sky|=box(BLUE[n])&(I[...,0]>I[...,2]+22)&(lab[...,0]>70)
    for b in c['keep']:
        if n not in POLY: sky&=~box([b])
    if n in POLY: sky&=~pm(POLY[n],H,W)
    if n in HOLES:
        L=lab[...,0]; z=pm([HOLES[n]],H,W); sky=np.where(z,(L>cv2.GaussianBlur(L,(0,0),14)+7)&(I[...,0]>I[...,2]+4)&top,sky)
    # drop speckles of "sky" inside dark/solid things and fg specks inside sky
    k=np.ones((3,3),np.uint8); sk=sky.astype(np.uint8)
    nb,lb,st,_=cv2.connectedComponentsWithStats(sk); 
    for j in range(1,nb):
        if st[j,4]<14: sk[lb==j]=0
    nb,lb,st,_=cv2.connectedComponentsWithStats(1-sk)
    small=np.zeros(nb,bool); 
    for j in range(1,nb):
        if st[j,4]<60 and True: small[j]=True
    sk[small[lb]]=1
    nb,lb,st,_=cv2.connectedComponentsWithStats(1-sk)
    for j in range(1,nb):
        if st[j,4]<9000 and cl[lb==j].all(): sk[lb==j]=1
    if n=='a-189': sk[:int(.24*H),:int(.2*W)]=1; sk[:int(.24*H),int(.86*W):]=1; sk[:int(.12*H),int(.62*W):]=1
    core=cv2.erode(sk,k,iterations=2).astype(np.float32); fg=cv2.erode(1-sk,k,iterations=2).astype(np.float32)
    B1,_=blurn(I,core,9); B2,k2=blurn(I,core,60); w=np.clip(cv2.GaussianBlur(core,(0,0),9)*6,0,1)[...,None]; B=B1*w+B2*(1-w)
    F1,_=blurn(I,fg,4); F2,_=blurn(I,fg,25); wf=np.clip(cv2.GaussianBlur(fg,(0,0),4)*6,0,1)[...,None]; F=F1*wf+F2*(1-wf)
    d=F-B; a=((I-B)*d).sum(-1)/((d*d).sum(-1)+60)
    a=np.clip((a-.10)/.75,0,1)
    a=np.where(core>0,0,np.where(fg>0,1,a)); 
    a=np.where(yy>c['hor']*H,1,a).astype(np.float32)
    if n=='m-garden': r=np.clip((yy/H-.27)/.15,0,1); a=np.maximum(a,r*r*(3-2*r)).astype(np.float32)
    # recover foreground colour (remove sky spill)
    aa=np.maximum(a,.12)[...,None]; J=np.clip((I-(1-aa)*B)/aa,0,255); J=np.where(a[...,None]>.98,I,J)
    lim=np.maximum(F,I); J=np.minimum(J,lim+25)
    out=np.dstack([J,a*255]).clip(0,255).astype(np.uint8); cv2.imwrite(S+f'cut/{n}.png',out)
    for col,nm in (((184,213,230),'sand'),((55,41,31),'dark')):
        o=J*a[...,None]+np.array(col,np.float32)*(1-a[...,None]); cv2.imwrite(S+f'cut/{n}_{nm}.jpg',o.clip(0,255).astype(np.uint8))
if __name__=='__main__':
    with ProcessPoolExecutor() as p: list(p.map(run,sys.argv[1:] or C))
