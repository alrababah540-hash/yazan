import json,math
from datetime import date
S=json.load(open('sched.json'))
rows=[('naseem','Naseem AlJurf','1BR · AED 1.20M',1204393,'AED 1.23M','by keys','',None),
('wilds','The Wilds','1BR · AED 1.60M · promo*',1600000,'AED 1.60M','by keys','',None),
('samana1','SAMANA · Project 1','1BR · ~AED 1.00M',998889,'AED 0.40M','by keys','+ 0.64M after',None),
('samana2','SAMANA · Project 2','Studio · AED 0.63M',630000,'AED 0.66M','by keys','',None)]
W,X0,X1=1664,400,1370
def mx(ds):
    y,m,d=map(int,ds.split('-')); return (y-2027)*12+(m-1)+(d-1)/30
M=mx('2034-05-01'); sx=lambda ds: X0+(X1-X0)*mx(ds)/M
k=44/math.sqrt(560000)
top=56; RH=118; H=top+RH*len(rows)+8
o=[f'<svg aria-label="Payment timeline 2027 to 2034 for the four projects: each circle is one payment, sized by amount; the key marks handover. Naseem is fully paid by December 2027; The Wilds and SAMANA Project 2 by mid-2029; SAMANA Project 1 pays 36% before keys in December 2028 and 64% in monthly instalments to April 2034." width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block">']
o.append('<style>text{font-family:Inter,Arial,sans-serif}</style>')
for yr in range(2027,2035):
    x=sx(f'{yr}-01-01'); o.append(f'<line x1="{x:.1f}" y1="{top-14}" x2="{x:.1f}" y2="{H-4}" stroke="#E2DACD" stroke-width="1"/>')
    o.append(f'<text x="{x:.1f}" y="30" font-size="24" fill="#6B645A" text-anchor="middle">{yr}</text>')
for i,(key,name,sub,price,big,lab,extra,_) in enumerate(rows):
    cy=top+RH*i+RH/2
    o.append(f'<line x1="0" y1="{top+RH*i}" x2="{W}" y2="{top+RH*i}" stroke="#D5CCBE" stroke-width="1"/>')
    o.append(f'<text x="0" y="{cy-6:.0f}" font-size="32" fill="#1E1D1B" style="font-family:Newsreader,Georgia,serif">{name}</text>')
    o.append(f'<text x="0" y="{cy+28:.0f}" font-size="24" fill="#6B645A">{sub}</text>')
    pays=S[key]['pay']; h=S[key]['h']
    xs=[sx(d) for d,_ in pays]
    o.append(f'<line x1="{xs[0]:.1f}" y1="{cy:.1f}" x2="{xs[-1]:.1f}" y2="{cy:.1f}" stroke="#A89A86" stroke-width="2"/>')
    agg={}
    for d,s in pays: agg[d]=agg.get(d,0)+s
    for d,s in agg.items():
        r=k*math.sqrt(price*s); after = d>h
        fill = '#A89A86' if after else '#3B3936'
        o.append(f'<circle cx="{sx(d):.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{0.9 if not after else 1}" stroke="#F5F2EC" stroke-width="1.5"/>')
    hx=sx(h)
    o.append(f'<line x1="{hx:.1f}" y1="{cy-48:.1f}" x2="{hx:.1f}" y2="{cy+48:.1f}" stroke="#8A5A3B" stroke-width="3"/>')
    o.append(f'<text x="{W}" y="{cy-4:.0f}" font-size="32" fill="#1E1D1B" text-anchor="end" style="font-family:Newsreader,Georgia,serif">{big}</text>')
    o.append(f'<text x="{W}" y="{cy+28:.0f}" font-size="24" fill="#6B645A" text-anchor="end">{lab+(" "+extra if extra else "")}</text>')
o.append(f'<line x1="0" y1="{top+RH*len(rows)}" x2="{W}" y2="{top+RH*len(rows)}" stroke="#D5CCBE" stroke-width="1"/>')
o.append('</svg>')
s=''.join(o); open('tl.svg','w').write(s); print(len(s),H)
