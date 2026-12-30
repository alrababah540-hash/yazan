import sys,pickle,pyarrow.dataset as ds,pyarrow.compute as pc,s3fs,shapely
B='overturemaps-us-west-2/release/2026-12-16.0/'
P={'building':('buildings',['00288','00385'],['id','names','height','num_floors','class','subtype','geometry']),
'segment':('transportation',['00071','00078'],['id','names','class','subtype','road_flags','geometry']),
'water':('base',['00025'],['id','names','class','subtype','geometry']),
'land':('base',['00016','00041'],['id','names','class','subtype','geometry']),
'land_use':('base',['00005','00008','00025'],['id','names','class','subtype','geometry']),
'place':('places',['00014'],['id','names','categories','confidence','geometry'])}
ty=sys.argv[1]; th,parts,cols=P[ty]
X0,Y0,X1,Y1=54.30,24.40,54.68,24.57
fs=s3fs.S3FileSystem(anon=True,client_kwargs={'region_name':'us-west-2'})
fl=[f for p in parts for f in fs.glob(B+f'theme={th}/type={ty}/part-{p}-*')]
d=ds.dataset(fl,filesystem=fs,format='parquet')
f=(pc.field('bbox','xmin')<X1)&(pc.field('bbox','xmax')>X0)&(pc.field('bbox','ymin')<Y1)&(pc.field('bbox','ymax')>Y0)
t=d.to_table(filter=f,columns=[c for c in cols if c in d.schema.names]).to_pylist()
for r in t: r['geometry']=shapely.from_wkb(r['geometry']); r['name']=(r.pop('names',None) or {}).get('primary')
pickle.dump(t,open(sys.argv[2]+f'/{ty}.pkl','wb')); print(ty,len(t),flush=True)
