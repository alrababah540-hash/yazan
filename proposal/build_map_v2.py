"""Neutral regional map for proposal v2. Coastline: @geo-maps/earth-lands-100m (OSM-derived, ODbL).
Pins are approximate (district level)."""
import json, math, sys, shapely
from shapely.geometry import shape, box
src, dst = sys.argv[1], sys.argv[2]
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
proj = [("1", 54.87, 24.86), ("2", 55.31, 25.08), ("3", 55.13, 24.99), ("4", 55.21, 24.86)]
places = [("Abu Dhabi", 54.37, 24.47, "c", "start", 14, -14), ("Downtown Dubai", 55.274, 25.197, "c", "end", -14, -10),
          ("DXB", 55.364, 25.253, "a", "end", -14, 8), ("DWC", 55.161, 24.896, "a", "end", -16, 8),
          ("Zayed Intl", 54.651, 24.433, "a", "start", 14, 8)]
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">',
     f'<rect width="{W}" height="{H}" fill="#D9DDD8"/>',
     f'<path d="{" ".join(paths)}" fill="#F1ECE3" stroke="#B5A897" stroke-width="1" fill-rule="evenodd"/>',
     '<style>text{font-family:Inter,Arial,sans-serif}</style>']
for lab, lo, la, k, anc, dx, dy in places:
    x, y = X(lo), Y(la)
    if k == "a":
        s.append(f'<rect x="{x-7:.0f}" y="{y-7:.0f}" width="14" height="14" fill="#3B3936" transform="rotate(45 {x:.0f} {y:.0f})"/>')
    else:
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#3B3936"/>')
    s.append(f'<text x="{x+dx:.0f}" y="{y+dy:.0f}" font-size="22" fill="#3B3936" text-anchor="{anc}">{lab}</text>')
for n, lo, la in proj:
    x, y = X(lo), Y(la)
    s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="20" fill="#8A5A3B" stroke="#F5F2EC" stroke-width="4"/>')
    s.append(f'<text x="{x:.0f}" y="{y+8:.0f}" font-size="22" font-weight="700" fill="#F5F2EC" text-anchor="middle">{n}</text>')
s.append(f'<text x="300" y="120" font-size="22" fill="#6B645A">Arabian Gulf</text>')
svg = "\n".join(s + ["</svg>"])
open(dst, "w").write(svg); print(W, H, len(svg))
