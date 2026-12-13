"""Regional map SVG for the proposal: OSM-derived coastline (@geo-maps/earth-lands-100m, ODbL),
equirectangular projection. Project pins are APPROXIMATE (district level), not plot boundaries."""
import json, math, sys, shapely
from shapely.geometry import shape, box
src = sys.argv[1]; dst = sys.argv[2]
BB = (54.30, 24.40, 55.45, 25.30)
W = 900; kx = math.cos(math.radians((BB[1]+BB[3])/2))
H = round(W * (BB[3]-BB[1]) / ((BB[2]-BB[0]) * kx))
X = lambda lo: (lo-BB[0]) / (BB[2]-BB[0]) * W
Y = lambda la: (BB[3]-la) / (BB[3]-BB[1]) * H
g = json.load(open(src)); clip = box(*BB); paths = []
geoms = [shape(f['geometry']) for f in g['features']] if 'features' in g else [shape(g)]
for gm in geoms:
    for p in (gm.geoms if hasattr(gm, 'geoms') else [gm]):
        if not p.envelope.intersects(clip): continue
        c = shapely.clip_by_rect(p, *BB)
        if not c.is_valid: c = c.buffer(0)
        for q in (c.geoms if hasattr(c, 'geoms') else [c]):
            if q.geom_type != "Polygon" or q.area < 2e-6: continue
            q = q.simplify(0.002)
            for ring in [q.exterior] + list(q.interiors):
                paths.append('M' + 'L'.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in ring.coords) + 'Z')
pins = [  # (label, lon, lat, kind)
 ("Naseem AlJurf (Ghantoot)", 54.87, 24.86, "p"),
 ("The Wilds (opp. Global Village)", 55.32, 25.06, "p"),
 ("SAMANA projects (Dubai South / DIC)", 55.09, 24.95, "p"),
 ("Abu Dhabi city", 54.37, 24.47, "c"), ("Downtown Dubai", 55.274, 25.197, "c"),
 ("DXB airport", 55.364, 25.253, "a"), ("Al Maktoum Intl (DWC)", 55.161, 24.896, "a"),
 ("AUH airport", 54.651, 24.433, "a"),
]
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" aria-label="Map of the Abu Dhabi–Dubai coast showing approximate locations of the three project districts">',
     f'<rect width="{W}" height="{H}" fill="#DCE7E2"/>',
     f'<path d="{" ".join(paths)}" fill="#F4EFE4" stroke="#B9A57A" stroke-width="1" fill-rule="evenodd"/>']
for lab, lo, la, k in pins:
    x, y = X(lo), Y(la)
    if k == "p":
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="#0F4D3A" stroke="#C9A961" stroke-width="4"/>')
    elif k == "a":
        s.append(f'<rect x="{x-7:.0f}" y="{y-7:.0f}" width="14" height="14" fill="#2B2B2B" transform="rotate(45 {x:.0f} {y:.0f})"/>')
    else:
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#2B2B2B"/>')
json.dump({"svg": "\n".join(s + ["</svg>"]), "W": W, "H": H,
           "pins": {lab: [round(X(lo)), round(Y(la))] for lab, lo, la, k in pins}}, open(dst, "w"))
print(W, H, len(paths), {lab: (round(X(lo)), round(Y(la))) for lab, lo, la, k in pins})
