import json,pickle,itertools,numpy as np,shapely
import sys
S=sys.argv[1]  # work dir holding ov/building.pkl and mk/*.json (projects/makers-district on branch ccr-d6a1a540-ot2g28)
s=json.load(open(S+'mk/site.json')); pos={b['id']:(b['position']['value'],(b.get('rotation') or {}).get('value')) for b in s['buildings']}
KX,KY=111320*np.cos(np.radians(24.5063)),110800
def m(lon,lat): return np.array([(lon-54.4152)*KX,(lat-24.5063)*KY])
B=[r for r in pickle.load(open(S+'ov/building.pkl','rb')) if abs(r['geometry'].centroid.x-54.4152)<.0012 and abs(r['geometry'].centroid.y-24.5046)<.001 and (r['height'] or 0)>30]
Q=np.array([m(b['geometry'].centroid.x,b['geometry'].centroid.y) for b in B]); H=np.array([b['height'] for b in B])
ids=['P0%d'%i for i in range(1,8)]
P=np.array([pos[i][0] for i in ids],float)
def tops(i):
    d=json.load(open(S+f'mk/{i}.json')); return [(k['id'],k['role'],k.get('base',{}).get('value') if isinstance(k.get('base'),dict) else k.get('base'),(k.get('top') or k.get('height') or {}).get('value'),k['footprint']['value']) for k in d['masses']]
hm=np.array([max(t[3] or 0 for t in tops(i)) for i in ids]); print('model tops',hm,'real',H,len(B))
best=[]
for perm in itertools.permutations(range(len(B)),7):
    q=Q[list(perm)]; p0=P-P.mean(0); q0=q-q.mean(0)
    U,D,V=np.linalg.svd(p0.T@q0); d=np.sign(np.linalg.det(U@V)); R=(U@np.diag([1,d])@V).T; k=(D*[1,d]).sum()/(p0**2).sum()
    e=np.sqrt(((q0-k*(p0@R.T))**2).sum(1).mean()); best.append((e,k,np.degrees(np.arctan2(R[1,0],R[0,0])),perm,q.mean(0)-k*R@P.mean(0),R))
best.sort(key=lambda b:b[0])
for e,k,a,perm,t,R in best[:4]: print(f'rms {e:.1f} m scale {k:.3f} m/u rot {a:.1f} heights',H[list(perm)], 'corr %.2f'%np.corrcoef(hm,H[list(perm)])[0,1])
for e,k,a,perm,t,R in best[:2]:
    for w in ['W01','W02','W03']:
        c=k*R@np.array(pos[w][0],float)+t; print(w,pos[w],'->',c.round(),'lon/lat',round(54.4152+c[0]/KX,5),round(24.5063+c[1]/KY,5))
for w in ['W01','W02','W03']: print(w,[(a,b,c,d,np.array(f).round().tolist()) for a,b,c,d,f in tops(w)])
print([m(x,y).round().tolist() for x,y in [(54.41364,24.50795),(54.41894,24.50363),(54.41311,24.50748),(54.4142,24.5068),(54.41519,24.50606)]])
