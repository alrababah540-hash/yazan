"""Builds the villas/townhouses report page: injects the OSM land map path into the template."""
import json, math, pathlib
root = pathlib.Path(__file__).resolve().parent
d = json.load(open(root.parent / 'data/abudhabi_map_v2.json'))
S = 20  # metres per SVG unit
W, H = 22793.6, 14374.6
def ring(pts):
    out, last = [], None
    for x, y in pts:
        p = (round((x + W) / S), round((H - y) / S))
        if p != last: out.append(p); last = p
    if len(out) < 3: return ''
    return 'M' + 'L'.join(f'{a},{b}' for a, b in out) + 'Z'
paths = []
for g in d['land']:
    dd = ring(g['outer']) + ''.join(ring(h) for h in g.get('holes', []))
    if dd: paths.append(f'<path d="{dd}"/>')
path = ''.join(paths)
cx, cy = d['centre']
proj = {'cx': cx, 'cy': cy, 'kx': 111320 * math.cos(math.radians(cy)), 'ky': 110574, 'W': W, 'H': H, 'S': S,
        'vw': round(2 * W / S), 'vh': round(2 * H / S)}
html = (root / 'template.html').read_text()
html = html.replace('__LAND__', path).replace('__PROJ__', json.dumps(proj)).replace('__VB__', f"0 0 {proj['vw']} {proj['vh']}")
(root / 'index.html').write_text(html)
print('ok', len(html))
