import json,requests,pickle,concurrent.futures as cf
import sys
OUT=sys.argv[1]  # routes.json
P=(54.4152,24.5063)
D={'reem_central_park':(54.4077,24.5046),'reem_mall':(54.4004,24.4884),'adgm_galleria':(54.3893,24.5013),'louvre':(54.3990,24.5330),'zayed_national_museum':(54.4055,24.5325),'guggenheim':(54.3990,24.5390),'corniche_beach':(54.3405,24.4745),'wtc_downtown':(54.3572,24.4879),'qasr_al_hosn':(54.3547,24.4822),'airport_terminal_a':(54.6400,24.4530),'yas_mall':(54.6085,24.4885)}
def r(k):
    x,y=D[k]; u=f'https://router.project-osrm.org/route/v1/driving/{P[0]},{P[1]};{x},{y}?overview=full&geometries=geojson&steps=true'
    j=requests.get(u,timeout=40).json(); return k,j
out={}
with cf.ThreadPoolExecutor(3) as ex:
    for k,j in ex.map(r,D):
        R=j['routes'][0]; out[k]=dict(min=R['duration']/60,km=R['distance']/1000,geom=R['geometry']['coordinates'],snap=[w['location']+[w['distance']] for w in j['waypoints']])
        names=[]
        for s in R['legs'][0]['steps']:
            n=s.get('name') or s.get('ref') or ''
            if s['distance']>400 and n and (not names or names[-1]!=n): names.append(n)
        print(f"{k:24s} {R['duration']/60:5.1f} min {R['distance']/1000:5.1f} km  snap {[round(w['distance']) for w in j['waypoints']]} via {' > '.join(names)[:150]}")
json.dump(out,open(OUT,'w'))
