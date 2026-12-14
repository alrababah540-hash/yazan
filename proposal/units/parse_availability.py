"""Parses the three availability documents into availability.json (1 BR and 2 BR units only)."""
import re, json, subprocess
S = '/tmp/claude-0/s/086188888755/scratchpad/'
UP = '/root/.claude/uploads/d8468325-1d1f-5ead-93a4-5f51a81f7fed/'
out = {}
aj = subprocess.run(['pdftotext', '-layout', UP + 'f2b70678-al_jurf_apartments_availability.pdf', '-'], capture_output=True, text=True).stdout
out['naseem'] = [dict(unit=m[1], beds=int(m[2]), type=m[3].title(), view=m[4].title(), price=round(float(m[5].replace(',', ''))))
                 for m in re.finditer(r'(NJ-B\d-\d+)\s+(?:Al Jurf\s+)?(\d) Bedroom\s+(LOFT|Apartment)\s+(COMMUNITY VIEW|SEA VIEW)\s+AED([\d,\.]+)', aj) if int(m[2]) <= 2]
pb = open(S + 'aldar_pb.txt').read()
i = pb.index('UNITS 1–20 OF 21'); seg = pb[i:pb.index('ENTRY PRICE', i)]
out['wilds'] = [dict(unit=m[1], beds=int(m[2]), sqm=float(m[3]), sqft=round(float(m[3]) * 10.7639, 1), price=int(m[4].replace(',', '')))
                for m in re.finditer(r'(B\d-\d\d-\d\d)\s+(\d)BR\s+Not supplied\s+([\d\.]+)\s+\S+\s+([\d,]+)', seg)]
si = open(S + 'samana_inv.txt').read()
def sam(name, nxt=None):
    i = si.index('\n ' + name + '\n'); seg = si[i:si.index(nxt, i)] if nxt else si[i:]
    return [dict(unit=m[1], floor=m[2], beds=int(m[3]), type=f'{m[3]} Bedroom' + (m[4] or ''), sqft=int(m[5].replace(',', '')),
                 price=int(m[6].replace(',', '')), list_price=int(m[7].replace(',', '')), psf=int(m[8].replace(',', '')), view=m[9].strip())
            for m in re.finditer(r'^\s+(\d{3,4})\s+(\d+\w*)\s+(\d) Bedroom( \+ S)?\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+(.+?[Vv]iew)', seg, re.M)]
out['sh2'] = sam('Samana South Haven 2', 'Samana Downtown One')
out['dt1'] = sam('Samana Downtown One')
for k, v in out.items():
    print(k, len(v), [(b, sum(1 for u in v if u['beds'] == b)) for b in (1, 2)], min(u['price'] for u in v), max(u['price'] for u in v))
json.dump(out, open('availability.json', 'w'), indent=1)
