"""Concept 5: one gesture swept with a simulated broad nib."""
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from geom import *
def bez(*c,n=70):
    """Chain of cubics: [p0,c1,c2,p1],[c1,c2,p2]..."""
    out=[];p=None
    for q in c:
        if p is None: p,q=q[0],q[1:]
        a,b,e=[np.array(v,float) for v in q];p=np.array(p,float);t=np.linspace(0,1,n,endpoint=False)[:,None]
        out.append((1-t)**3*p+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*e);p=e
    return np.vstack(out+[p[None]])
def sweep(c,nib=30,thin=6,ang=38,taper=(.06,.12)):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];L=s[-1];a=np.radians(ang);th=np.linspace(0,2*np.pi,28,endpoint=False)
    E=np.c_[nib/2*np.cos(th)*np.cos(a)-thin/2*np.sin(th)*np.sin(a),nib/2*np.cos(th)*np.sin(a)+thin/2*np.sin(th)*np.cos(a)]
    f=np.minimum(1,np.minimum(s/L/taper[0] if taper[0] else 9,(1-s/L)/taper[1]));f=.12+.88*np.sin(np.clip(f,0,1)*np.pi/2)
    polys=[Polygon(np.vstack([c[i]+E*f[i],c[i+1]+E*f[i+1]])).convex_hull for i in range(len(c)-1)]
    return unary_union(polys).simplify(.35)
def topath(g):
    r=P();n=r.getPen()
    for q in(g.geoms if hasattr(g,'geoms') else [g]):
        for ring in [q.exterior,*q.interiors]:
            c=list(ring.coords)[:-1];n.moveTo(c[0]);[n.lineTo(v) for v in c[1:]];n.closePath()
    r.simplify(fix_winding=True);return r
def signature(tail=2960):
    N=dict(nib=44,thin=7,ang=28)
    A=bez([(-40,120),(20,-10),(110,-20),(210,190)],[(330,440),(440,690),(520,770)],[(545,520),(560,240),(640,-30)])
    Z=bez([(120,262),(330,205),(640,300),(860,392)],[(960,432),(1060,452),(1170,440)],[(1010,330),(850,160),(742,-6)],[(1000,-34),(1000+(tail-742)*.32,64),(tail,34)])
    a=sweep(A,taper=(.10,.05),**N);z=sweep(Z,taper=(.05,.30),**N)
    return topath(unary_union([a,z])),topath(sweep(bez([(1330,640),(1326,570),(1300,510),(1262,470)]),40,12,30,(.0,.75)))
