"""Solve the fact-sheet hero render's camera against the Marsa View massing (2-point perspective, level camera).
Site frame: X along shore (SE +), Y up, Z landward + . Pixels are in the 833x500 source image."""
import numpy as np, json, sys
from scipy.optimize import least_squares
HZ = 346.0
# (tower u-centre key, corner, level) -> observed (x, y or None)
OBS = [('E','SW','r',60,None),('E','SE','r',160,None),('E','NE','r',281,None),('E','SE','b',160,263),('E','NE','b',281,278),
 ('M','SW','r',301,38),('M','SE','r',366,24),('M','NE','r',413,70),('M','SE','b',366,297),('M','NE','b',413,300),
 ('W','SW','r',414,120),('W','SE','r',461,112),('W','NE','r',486,140),('W','SE','b',461,315),('W','NE','b',486,318)]
# corner naming as seen: SE = nearest (sea side, SE end); SW = land side, SE end; NE = sea side, NW end
def pt(p, tw, c, lv):
    camx, camh, camz, yaw, f, w, d, base, top, uE, uW, dz = p
    u = {'E': uE, 'M': 0, 'W': uW}[tw]; X = u + (w/2 if c in ('SE','SW') else -w/2); Z = (d/2 if c == 'SW' else -d/2) + (dz if tw=='W' else 0); Y = top if lv == 'r' else base
    dx, dz_ = X-camx, Z-camz; fx, fz = np.sin(yaw), np.cos(yaw); rx, rz = -fz, fx   # forward, right (viewed from above, Z landward)
    de = dx*fx+dz_*fz; ri = dx*rx+dz_*rz
    return 416.5+f*ri/de, HZ-f*(Y-camh)/de
prior = dict(w=(54,5), d=(32,3), base=(19,2), top=(102,1), uE=(98,6), uW=(-86,6), dz=(0,3), camh=(6,4))
def res(p):
    r = []
    for tw,c,l,x,y in OBS:
        a,b = pt(p,tw,c,l); r.append(a-x);
        if y is not None: r.append(b-y)
    v = dict(zip('camx camh camz yaw f w d base top uE uW dz'.split(), p)); return np.array(r+[(v[k]-m)/s for k,(m,s) in prior.items()])
best=None
for cx in (180,260,340):
  for cz in (-60,-110,-170):
    for yaw in (-1.0,-1.3,-.8):
      for f in (500,800,1200):
        s = least_squares(res,[cx,6,cz,yaw,f,54,32,19,102,98,-86,0],loss='soft_l1',max_nfev=300)
        if best is None or s.cost<best.cost: best=s
n='camx camh camz yaw f w d base top uE uW dz'.split(); P=dict(zip(n,best.x)); print({k:round(float(v),3) for k,v in P.items()},'cost',round(best.cost,2))
for tw,c,l,x,y in OBS: a,b=pt(best.x,tw,c,l); print(tw,c,l,(x,y),(round(a,1),round(b,1)))
json.dump({k:float(v) for k,v in P.items()},open(sys.argv[1],'w'))
