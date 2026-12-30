"""Overture 2026-12-16 extracts + OSRM routes -> compact local-metre city data for the Marsa View location film.
usage: prep_city.py <dir with *.pkl extracts> <routes.json> <out dir>
Local frame: x = east, y = north, metres, origin = Marsa View site entrance (54.4152 E, 24.5063 N)."""
import sys, json, pickle, numpy as np, shapely
from shapely import affinity, STRtree
from shapely.ops import unary_union
SRC, ROUTES, OUT = sys.argv[1:4]
LON0, LAT0 = 54.4152, 24.5063
KX, KY = 111320 * np.cos(np.radians(LAT0)), 110800
def loc(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] - LON0) * KX, (c[:, 1] - LAT0) * KY])
def load(t): return pickle.load(open(f'{SRC}/{t}.pkl', 'rb'))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1]
rng = np.random.default_rng(7)

R = json.load(open(ROUTES))
routes = {k: np.array([[(x - LON0) * KX, (y - LAT0) * KY] for x, y in R[k]['geom']]) for k in ('adgm_galleria', 'louvre', 'wtc_downtown', 'airport_terminal_a')}
corridor = unary_union([shapely.LineString(v).simplify(30).buffer(2200) for v in routes.values()] + [shapely.Point(0, 0).buffer(7000)])
aoi = shapely.box(-11800, -11500, 26500, 7000)
shapely.prepare(corridor)

# land: everything mapped as land/island; the project's own reclaimed plot is included in it
land = unary_union([loc(r['geometry']).buffer(0) for r in load('land') if r['subtype'] == 'land' and r['geometry'].geom_type.endswith('Polygon')]).intersection(aoi)
water = unary_union([loc(r['geometry']).buffer(0) for r in load('water') if r['subtype'] in ('canal', 'water', 'river') and r['geometry'].geom_type.endswith('Polygon')])
land = land.difference(water).buffer(1.5).buffer(-1.5).simplify(2.5)
L = [p for p in polys(land) if p.area > 1500]
print('land polys', len(L), 'km2', sum(p.area for p in L) / 1e6)
parks = [loc(r['geometry']).simplify(3) for r in load('land_use') if r['subtype'] in ('park', 'golf') and r['class'] in ('park', 'fairway', 'golf_course', 'rough') and r['geometry'].geom_type.endswith('Polygon')]
parks = [q for p in parks for q in polys(p) if q.area > 2500 and corridor.intersects(q)]

# buildings: mapped height > floors*3.7 > estimate from mapped neighbours and footprint
B = [(loc(r['geometry']), r) for r in load('building') if r['geometry'].geom_type.endswith('Polygon')]
C = np.array([[g.centroid.x, g.centroid.y] for g, _ in B]); A = np.array([g.area for g, _ in B])
H = np.array([r['height'] or (r['num_floors'] or 0) * 3.7 or np.nan for _, r in B], float); known = ~np.isnan(H)
from scipy.spatial import cKDTree
T = cKDTree(C[known]); hk = H[known]
d, i = T.query(C, k=6); w = 1 / (d + 40) ** 2; near = (hk[i] * w).sum(1) / w.sum(1); conf = np.clip(1 - d[:, 0] / 500, 0, 1)
est = np.where(A < 180, 6, np.where(A < 420, 10, np.where(A < 2600, 14 + 18 * conf, 13)))
est = np.where((A > 380) & (A < 2600), est * (1 - conf * .7) + near * conf * .7, est) * rng.uniform(.75, 1.25, len(A))
H = np.where(known, H, est)
keep = corridor.contains(shapely.points(C)) & (A > 55)
site = shapely.Polygon([(-215, 131), (-158, 190), (40, 20), (0, -40)])   # cleared: the three towers + podium stand here
out = []
for (g, r), h, k in zip(B, H, keep):
    if not k or site.intersects(g.centroid): continue
    dist = np.hypot(*np.array(g.centroid.coords[0])); s = g.simplify(.6 if dist < 3000 else 1.5)
    for p in polys(s):
        out.append([round(float(h) * 10)] + [int(round(v * 10)) for xy in shapely.geometry.polygon.orient(p).exterior.coords[:-1] for v in xy])
print('buildings', len(out), 'mapped heights', int((known & keep).sum()))

W = {'motorway': 20, 'trunk': 17, 'primary': 14, 'secondary': 12, 'tertiary': 9, 'residential': 6, 'unclassified': 6, 'service': 4}
roads = []
for r in load('segment'):
    c = r['class']
    if c not in W or r['geometry'].geom_type != 'LineString': continue
    g = loc(r['geometry'])
    if not corridor.intersects(g) or (c == 'service' and np.hypot(*g.centroid.coords[0]) > 2500): continue
    fl = [v for f in (r.get('road_flags') or []) for v in (f.get('values') or [])]
    if 'is_tunnel' in fl: continue
    roads.append([list(W).index(c), int('is_bridge' in fl)] + [int(round(v * 10)) for xy in g.simplify(1).coords for v in xy])
print('roads', len(roads))
ring = lambda q: [int(round(v * 10)) for xy in q.coords[:-1] for v in xy]
J = lambda n, o: json.dump(o, open(f'{OUT}/{n}.json', 'w'), separators=(',', ':'))
J('buildings', out); J('roads', {'w': list(W.values()), 'r': roads})
J('land', [[ring(p.exterior)] + [ring(h) for h in p.interiors if shapely.Polygon(h).area > 400] for p in L])
J('parks', [[ring(p.exterior)] for p in parks])
J('routes', {k: {'min': round(R[k]['min'], 1), 'km': round(R[k]['km'], 1), 'pts': [round(float(v), 1) for p in np.array(shapely.LineString(routes[k]).simplify(1).coords) for v in p]} for k in routes})
