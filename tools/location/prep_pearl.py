"""Concept 2 data: rounded footprints + distance-to-coast field (for the sea's contour bands). usage: prep_pearl.py data/location data/location_pearl"""
import json,sys,numpy as np,shapely
from shapely.geometry import polygon
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,gaussian_filter
A,O=sys.argv[1:3]; B=json.load(open(A+'/buildings.json')); out=[]
for b in B:
    P=np.array(b[1:],float).reshape(-1,2)/10
    if len(P)<3: continue
    p=shapely.Polygon(P).buffer(0)
    if p.is_empty: continue
    if p.geom_type!='Polygon': p=max(p.geoms,key=lambda g:g.area)
    a=p.area; near=np.hypot(*P.mean(0))<9500
    if near and a>160:
        r=min(9,.24*np.sqrt(a)*min(1,4*np.pi*a/p.length**2+.25)); q=p.buffer(-r,quad_segs=3).buffer(r,quad_segs=3 if a>500 else 2)
        if q.geom_type=='Polygon' and q.area>.8*a: p=q.simplify(.12)
    out.append([b[0]]+[int(round(v*10)) for xy in polygon.orient(p).exterior.coords[:-1] for v in xy])
json.dump(out,open(O+'/buildings.json','w'),separators=(',',':')); print(len(out),sum(len(b) for b in out)//2,'verts')
X0,Y0,X1,Y1,M=-11800,-11500,26500,7000,16; W,H=int((X1-X0)/M),int((Y1-Y0)/M); im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im)
f=lambda r:[((r[i]/10-X0)/M*2,(r[i+1]/10-Y0)/M*2) for i in range(0,len(r),2)]
for P in json.load(open(A+'/land.json')):
    d.polygon(f(P[0]),fill=255)
    for h in P[1:]: d.polygon(f(h),fill=0)
sea=np.array(im)<128; D=distance_transform_edt(sea)*M/2; D=gaussian_filter(D,2.2)[::2,::2][:H,:W]
np.clip(D*8,0,65535).astype('<u2').tofile(O+'/coast.bin'); json.dump(dict(w=W,h=H,x0=X0,y0=Y0,m=M),open(O+'/coast.json','w')); print(W,H,D.max())
