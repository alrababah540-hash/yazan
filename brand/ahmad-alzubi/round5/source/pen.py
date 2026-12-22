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
