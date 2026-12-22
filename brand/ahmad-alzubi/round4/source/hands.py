"""Round 4: more in the spirit of 'Everyday hand'. S = stacked, L = one line."""
from sign import *
N='nothing-you-could-do';FL=dict(h=210,w=52,dy=40)
def bb(ps): return U(*ps).bounds
def two(n,dx,gap,flick=None,close=0,s2=1.0,rot=4,extra=None,size=1000):
    """Alzu'bi under Ahmad: dx = shift of its left edge, gap = distance between the baselines."""
    a=word(n,'Ahmad',size);b=word(n,'Alzu’bi',size*s2,close,flick);A=bb(a);B=bb(b);b=[T(p,A[0]-B[0]+dx,-gap) for p in b]
    return fin(a+b+(extra(bb(a),bb(b)) if extra else []),rot)
def one(n,ov,flick=None,close=0,rot=4,extra=None):
    a=word(n,'Ahmad');b=word(n,'Alzu’bi',close=close,flick=flick);d=ob(a)[2]-b[0].bounds[0]-ov;b=[T(p,d) for p in b]
    return fin(a+b+(extra(bb(a),bb(b)) if extra else []),rot)
def line(x0,y0,x1,y1,w=42,t=22,bow=30): return [stroke([[(x0,y0),(x0+(x1-x0)*.35,y0+(y1-y0)*.35+bow),(x0+(x1-x0)*.7,y0+(y1-y0)*.7+bow),(x1,y1)]],w,t,30,(.03,.5))]
def zed(x0,x1,y,w=40): return [stroke([[(x0,y),(x0+(x1-x0)*.4,y+30),(x0+(x1-x0)*.7,y+40),(x1,y+50)],[(x1-220,y-30),(x1-520,y-110),(x1-760,y-170)],[(x1-450,y-150),(x1-180,y-130),(x1+140,y-100)]],w,20,50,(.02,.35))]
def shared():
    """One tall A starts both names."""
    A=write(N,'A',1850)[0][1];a=write(N,'Ahmad')[1:];b=word(N,'Alzu’bi',1000,20,FL)[1:];q=A.bounds
    a=[p for _,p in a];x=q[2]-40
    a=[T(p,x-bb(a)[0]-70,640) for p in a];b=[T(p,x-bb(b)[0]+40,-60) for p in b]
    return fin([A]+a+b,4)
def big():
    """Small Ahmad resting on a large Alzu'bi."""
    a=word(N,'Ahmad',620);b=word(N,'Alzu’bi',1120,20,dict(h=230,w=56,dy=20));A=bb(a);B=bb(b);b=[T(p,-B[0],-640) for p in b];a=[T(p,-A[0]+610,150) for p in a]
    return fin(a+b,4)
S={1:lambda:two(N,330,790,FL,20),
2:lambda:two(N,0,830,FL,20,extra=lambda a,b:line(b[0]+330,b[1]-20,b[2]+170,b[1]+70)),
3:shared,
4:lambda:two('la-belle-aurore',260,810,dict(h=220,w=62,dy=30),60),
5:lambda:two('bad-script',300,1130,dict(h=230,w=44,dy=0),150,rot=3),
6:big,
7:lambda:two('waiting-for-the-sunrise',420,850,rot=6,extra=lambda a,b:line(a[0]+60,b[1]-90,b[2]+60,b[1]-30,34,18)),
8:lambda:two(N,560,800,FL,20,extra=lambda a,b:zed(b[0]+300,b[2]+20,b[1]+40)),
9:lambda:two('marck-script',260,900,dict(h=200,w=60,dy=110),-60),
10:lambda:two('reenie-beanie',240,900,rot=5,size=1200,extra=lambda a,b:line(b[0]-120,b[1]-60,b[2]+120,b[1]+0,40,22))}
L={11:lambda:one(N,40,FL,20,extra=lambda a,b:zed(b[0]-300,b[2]+20,-240)),
12:lambda:one('la-belle-aurore',20,dict(h=220,w=62,dy=30),60),
13:lambda:one('bad-script',20,dict(h=230,w=44,dy=0),150,extra=lambda a,b:line(a[0]+500,-170,b[2]+120,-90,34,18)),
14:lambda:one('waiting-for-the-sunrise',-90,rot=5)}
ALL={**S,**L};get=lru_cache(None)(lambda n:ALL[n]())
