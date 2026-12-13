import json,math
S=json.load(open('sched2.json')); R=json.load(open('/home/user/yazan/proposal/results_v2.json'))
rows=[('naseem','Naseem AlJurf','1BR · AED 1.20m','AED 1.23m by keys','nothing after keys'),
('wilds','The Wilds','1BR · AED 1.67m','AED 1.68m by keys','50% falls on keys'),
('dt1','Downtown One','2BR · AED 1.55m','AED 1.07m by keys','+ AED 0.54m after keys'),
('sh2','South Haven 2','Studio · AED 0.64m','AED 0.42m by keys','+ AED 0.26m after keys')]
W,X0,X1=1664,330,1290
def mx(ds):
    y,m,d=map(int,ds.split('-')); return (y-2027)*12+(m-1)+(d-1)/30
M=mx('2033-07-01'); sx=lambda ds: X0+(X1-X0)*mx(ds)/M
k=44/math.sqrt(836850)
top=50; RH=124; H=top+RH*len(rows)+4
o=[f'<svg aria-label="Payment timeline 2027 to 2033: each circle is one payment, sized by amount, dark before keys and light after keys; a vertical mark shows handover. Naseem is fully paid by December 2027. The Wilds pays 50% before keys and 50% at handover in June 2030. Downtown One pays 65% by December 2029 and 35% monthly to November 2032. South Haven 2 pays 60% by about December 2029 and 40% monthly to April 2033." width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block">']
o.append('<style>text{font-family:Inter,Arial,sans-serif}</style>')
for yr in range(2027,2034):
    x=sx(f'{yr}-01-01'); o.append(f'<line x1="{x:.1f}" y1="{top-12}" x2="{x:.1f}" y2="{H-4}" stroke="#E2DACD" stroke-width="1"/>')
    o.append(f'<text x="{x:.1f}" y="26" font-size="24" fill="#6B645A" text-anchor="middle">{yr}</text>')
for i,(key,name,sub,big,lab) in enumerate(rows):
    cy=top+RH*i+RH/2; price=R[key]['price']; fees=R[key]['fees']
    o.append(f'<line x1="0" y1="{top+RH*i}" x2="{W}" y2="{top+RH*i}" stroke="#D5CCBE" stroke-width="1"/>')
    o.append(f'<text x="0" y="{cy-6:.0f}" font-size="32" fill="#1E1D1B" style="font-family:Newsreader,Georgia,serif">{name}</text>')
    o.append(f'<text x="0" y="{cy+28:.0f}" font-size="24" fill="#6B645A">{sub}</text>')
    pays=S[key]['pay']; h=S[key]['h']
    xs=[sx(d) for d,_ in pays]
    o.append(f'<line x1="{min(xs):.1f}" y1="{cy:.1f}" x2="{max(xs):.1f}" y2="{cy:.1f}" stroke="#A89A86" stroke-width="2"/>')
    agg={}
    for d,s in pays: agg[d]=agg.get(d,0)+s*price
    first=min(agg); agg[first]+=fees
    for d,a in sorted(agg.items()):
        r=max(3.5,k*math.sqrt(a)); after=d>h
        o.append(f'<circle cx="{sx(d):.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{"#A89A86" if after else "#3B3936"}" stroke="#F5F2EC" stroke-width="1.5"/>')
    hx=sx(h)
    o.append(f'<line x1="{hx:.1f}" y1="{cy-50:.1f}" x2="{hx:.1f}" y2="{cy+50:.1f}" stroke="#8A5A3B" stroke-width="3"/>')
    o.append(f'<text x="{W}" y="{cy-6:.0f}" font-size="32" fill="#1E1D1B" text-anchor="end" style="font-family:Newsreader,Georgia,serif">{big}</text>')
    o.append(f'<text x="{W}" y="{cy+28:.0f}" font-size="24" fill="#6B645A" text-anchor="end">{lab}</text>')
o.append(f'<line x1="0" y1="{top+RH*len(rows)}" x2="{W}" y2="{top+RH*len(rows)}" stroke="#D5CCBE" stroke-width="1"/>')
o.append('</svg>')
s=''.join(o); open('tl2.svg','w').write(s); print(len(s),H)
