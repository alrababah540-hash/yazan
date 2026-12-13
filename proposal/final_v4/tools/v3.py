"""Builds the v3 deck (new design): deck.css, deck.json and all slides."""
import json, os, re, html

S = '/tmp/claude-0/s/086188888755/scratchpad/'
P = S + 'final/project/'
I = json.load(open(S + 'gen/img3.json'))
LOGO = {'aldar': 'b69ebb8647c0b13c4910b504c5519e33', 'samana': 'ed589aceb9a92a1b2410a75e81e3e2d8', 'imkan': 'c08bc570111f3b52062c8bb0776eea6a'}
img = lambda k: f'/_blob/{I[k]}'
e = html.escape

CSS = r"""
:root {
  --bg: #FFFFFF; --sand: #F3EEE6; --sand2: #E6DDCF; --sea: #0D4C57; --sea2: #2C6E78; --mist: #DCE9EA;
  --ink: #142629; --body: #3F5053; --mute: #6E7C7E; --gold: #C08A2E; --line: #E2DCD2;
}
section { padding: 88px 96px 120px; background: var(--bg); color: var(--ink);
  font-family: 'Inter', Arial, sans-serif; display: flex; flex-direction: column; }
section.sand { background: var(--sand); }
section.sea { background: var(--sea); color: #fff; }
h1, h2, h3 { margin: 0; font-family: 'Plus Jakarta Sans', 'Inter', Arial, sans-serif; color: var(--ink); }
h1 { font-size: 104px; font-weight: 700; line-height: 1.02; letter-spacing: -.02em; }
h2 { font-size: 60px; font-weight: 700; line-height: 1.08; letter-spacing: -.015em; margin: 0 0 40px; max-width: 1500px; }
h3 { font-size: 34px; font-weight: 700; line-height: 1.15; }
section p { margin: 0; font-size: 28px; line-height: 1.4; color: var(--body); }
.k { font-size: 24px; font-weight: 600; color: var(--sea2); margin: 0 0 14px; }
.sea .k, .dark .k { color: #9FD0D4; }
.sea h1, .sea h2, .sea h3, .dark h1, .dark h2, .dark h3 { color: #fff; }
.sea p, .dark p { color: #E4EEEF; }
.s { font-size: 22px !important; line-height: 1.35 !important; color: var(--mute) !important; }
.pill { display: inline-flex; align-items: center; height: 52px; padding: 0 24px; border-radius: 26px; background: var(--sand);
  font-size: 24px; font-weight: 500; color: var(--ink); white-space: nowrap; }
.pill.sea { background: var(--sea); color: #fff; }
.pill.gold { background: var(--gold); color: #fff; }
.pill.ghost { background: rgba(255,255,255,.16); color: #fff; backdrop-filter: blur(6px); }
.pills { display: flex; flex-wrap: wrap; gap: 14px; }
.yr { display: inline-block; min-width: 118px; padding: 6px 16px; border-radius: 10px; background: var(--sea); color: #fff;
  font: 700 24px/1.2 'Plus Jakarta Sans', Arial, sans-serif; text-align: center; }
.yr.soft { background: var(--mist); color: var(--sea); }
.ph { position: absolute; background-size: cover; background-position: center; }
.ph .cap { position: absolute; left: 20px; bottom: 20px; }
.bg { position: absolute; inset: 0; background-size: cover; background-position: center; }
.shade { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(8,32,37,.82) 0%, rgba(8,32,37,.45) 45%, rgba(8,32,37,0) 75%); }
.shadeb { position: absolute; inset: 0; background: linear-gradient(0deg, rgba(8,32,37,.88) 0%, rgba(8,32,37,.35) 40%, rgba(8,32,37,0) 65%); }
.foot { position: absolute; left: 96px; right: 96px; bottom: 44px; display: flex; justify-content: space-between; }
section .foot p { font-size: 20px; color: var(--mute); }
.dark .foot p, .sea .foot p { color: rgba(255,255,255,.75); }
.card { background: #fff; border-radius: 20px; }
.num { font: 700 64px/1 'Plus Jakarta Sans', Arial, sans-serif; color: var(--sea); }
.dot { width: 14px; height: 14px; border-radius: 50%; background: var(--gold); flex: none; margin-top: 13px; }
ul.pts { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 18px; }
ul.pts li { display: flex; gap: 18px; font-size: 28px; line-height: 1.35; color: var(--body); }
ul.pts li b { color: var(--ink); font-weight: 600; }
.bar { display: flex; height: 60px; border-radius: 12px; overflow: hidden; }
.bar div { display: flex; align-items: center; padding: 0 18px; font-size: 22px; font-weight: 600; white-space: nowrap; }
.b1 { background: var(--sea); color: #fff; } .b2 { background: var(--sea2); color: #fff; } .b3 { background: var(--sand2); color: var(--ink); }
table.t { border-collapse: collapse; width: 100%; }
table.t td, table.t th { text-align: left; vertical-align: top; padding: 18px 20px; font-size: 24px; line-height: 1.3; color: var(--body); border-bottom: 1px solid var(--line); }
table.t th { font: 600 22px/1.3 'Inter', Arial, sans-serif; color: var(--mute); width: 230px; }
table.t td.h { font: 700 28px/1.2 'Plus Jakarta Sans', Arial, sans-serif; color: var(--ink); border-bottom: 3px solid var(--sea); }
.rise { animation: rise .7s cubic-bezier(.2,.7,.2,1) both; }
.d1 { animation-delay: .1s; } .d2 { animation-delay: .2s; } .d3 { animation-delay: .3s; } .d4 { animation-delay: .4s; }
.fadein { animation: fadein 1s ease-out both; }
@keyframes rise { from { opacity: 0; transform: translateY(16px); } }
@keyframes fadein { from { opacity: 0; } }
"""

N = {}
def foot(label='UAE investment proposal · December 2026'):
    return f'<div class="foot"><p>{label}</p><p>{{n}}</p></div>'

def sec(id, body, cls='', note='', label=None, fs=''):
    lab = label or 'UAE investment proposal · December 2026'
    return id, f'<section id="{id}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>\n{body}\n<div class="foot"{f" style={chr(34)}{fs}{chr(34)}" if fs else ""}><p>{lab}</p><p>{{n}}</p></div>\n<aside>{e(note)}</aside>\n</section>\n'

slides = []

# 1 cover
slides.append(sec('cover', f'''<div class="bg fadein" style="background-image:url({img('s_sky')})"></div><div class="shade"></div>
<div style="position:relative;margin-top:auto;margin-bottom:40px;max-width:1150px">
<p class="k rise" style="color:#F1D9A8">Investment proposal · December 2026</p>
<h1 class="rise d1" style="color:#fff">Four UAE projects worth owning now</h1>
<p class="rise d2" style="color:#E4EEEF;margin-top:28px;font-size:32px">AlJurf coast · South Dubai · Jebel Ali · Dubai South</p>
<p class="rise d3" style="color:#fff;margin-top:48px;font-size:28px"><b>Yazan Al Jalamneh</b> · Expora Realty · 050 500 4472</p>
</div>''', 'dark', 'Four projects, all with developer availability today. Every number in this deck comes from developer documents or government announcements.', 'Expora Realty · Private & confidential'))

# 2 overview
cards = [('n_canal', 'Naseem AlJurf', 'IMKAN · AlJurf, Abu Dhabi', 'Q2–Q3 2028', 'Keys and rent first'),
         ('w_tower', 'The Wilds Residences', 'Aldar × Dubai Holding', 'June 2030', 'Capital growth'),
         ('d_street', 'SAMANA Downtown One', 'SAMANA · Jebel Ali', 'Dec 2029', 'Easy long plan'),
         ('s_day', 'SAMANA South Haven 2', 'SAMANA · Dubai South', 'Completion TBC', 'Small ticket, rent')]
cs = ''.join(f'''<div class="rise d{i+1}" style="display:flex;flex-direction:column;gap:18px">
<div style="height:470px;border-radius:20px;background:url({img(k)}) center/cover"></div>
<h3>{n}</h3><p class="s" style="margin-top:-8px">{d}</p>
<div class="pills"><span class="pill sea">{c}</span><span class="pill">{b}</span></div></div>''' for i, (k, n, d, c, b) in enumerate(cards))
slides.append(sec('overview', f'''<p class="k rise">The selection</p><h2 class="rise">Four projects, each with a different job</h2>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px">{cs}</div>''', '',
'Naseem gives keys and rent soonest, The Wilds is the growth play, Downtown One is the easy long plan, South Haven 2 is the small-ticket rental play.'))

# 3 map (reuse coastline path from the earlier map)
old = open(P + 'slides/map.html').read() if os.path.exists(P + 'slides/map.html') else open(S + 'gen/map_old.html').read()
if not os.path.exists(S + 'gen/map_old.html'):
    open(S + 'gen/map_old.html', 'w').write(old)
old = open(S + 'gen/map_old.html').read()
coast = re.search(r'<path d="([^"]+)" fill="#F1ECE3"', old).group(1)
pins = [(446, 379, 1), (790, 190, 2), (650, 267, 3), (712, 379, 4)]
ICON = {
 'plane': '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>',
 'tower': '<path d="M12 1l1 7h1l.5 6H16l.5 9h-9l.5-9h1.5l.5-6h1z"/>',
 'palm': '<path d="M11.2 11.5Q10.6 17 8.5 23h2.4q1.6-5.8 1.9-11.5z"/><path d="M12 11C9 6.5 4.5 6.5 2 9c4-.8 7 .2 10 2zM12 11c3-4.5 7.5-4.5 10-2-4-.8-7 .2-10 2zM12 11c-1-5-4-7.5-7-8 3 2 5 4.5 7 8zM12 11c1-5 4-7.5 7-8-3 2-5 4.5-7 8z"/>',
 'ring': '<circle cx="12" cy="12" r="7.5" fill="none" stroke="#142629" stroke-width="2.6"/><circle cx="12" cy="12" r="2.6"/>',
 'dome': '<path d="M5 22v-8h14v8zM6.5 14c0-4.5 5.5-6.5 5.5-11 0 4.5 5.5 6.5 5.5 11zM1.8 22V9.5h1.7V22zM20.5 22V9.5h1.7V22z"/>',
 'flag': '<path d="M5 2h1.6v20H5zM7.6 3H20l-3 4 3 4H7.6z"/>',
 'museum': '<path d="M12 2 2 7h20zM4 9h2v10H4zm5 0h2v10H9zm4 0h2v10h-2zm5 0h2v10h-2zM2 20h20v2H2z"/>',
}
# (x, y, icon, label, anchor, label dx, label dy) in map units; positions approximate
marks = [(762, 89, 'tower', 'Burj Khalifa · Downtown', 'end', -26, 8), (833, 41, 'plane', 'DXB', 'end', -26, 8),
         (655, 158, 'palm', 'Palm Jumeirah', 'end', -26, 8), (548, 262, 'palm', 'Palm Jebel Ali', 'end', -26, 8),
         (684, 307, 'ring', 'Expo City', 'start', 26, 8), (668, 352, 'plane', 'DWC airport', 'end', -26, 8),
         (55, 716, 'dome', 'Abu Dhabi', 'start', 26, 8), (102, 651, 'museum', 'Saadiyat', 'start', 26, 8),
         (235, 694, 'flag', 'Yas Island', 'start', 26, 8), (275, 748, 'plane', 'Zayed Intl', 'start', 26, 8)]
pl = ''.join(f'<circle cx="{x}" cy="{y}" r="19" fill="#fff" stroke="#142629" stroke-width="1.6"/><g transform="translate({x-12.6} {y-12.6}) scale(1.05)" fill="#142629">{ICON[ic]}</g>'
             f'<text x="{x+dx}" y="{y+dy}" font-size="22" font-weight="600" fill="#142629" text-anchor="{a}" paint-order="stroke" stroke="#F7F3EC" stroke-width="5" stroke-linejoin="round">{n}</text>' for x, y, ic, n, a, dx, dy in marks)
pn = ''.join(f'<circle cx="{x}" cy="{y}" r="24" fill="#C08A2E" stroke="#fff" stroke-width="5"/><text x="{x}" y="{y+9}" font-size="26" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>' for x, y, n in pins)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 776" width="900" height="776" role="img" aria-label="Map of the coast from Abu Dhabi to Dubai with the four projects">
<style>text{{font-family:Inter,Arial,sans-serif}}</style><rect width="900" height="776" fill="#CFE3E6"/>
<path d="{coast}" fill="#F7F3EC" stroke="#A9C7CB" stroke-width="1.5" fill-rule="evenodd"/>{pl}{pn}
<text x="300" y="120" font-size="26" fill="#2C6E78" font-style="italic">Arabian Gulf</text></svg>'''
locs = [('Naseem AlJurf', 'AlJurf coast, between Abu Dhabi and Dubai'), ('The Wilds Residences', 'South Dubai, next to Al Barari'),
        ('SAMANA Downtown One', 'Jebel Ali, by the Metro Red Line'), ('SAMANA South Haven 2', 'Dubai South, beside DWC airport')]
ls = ''.join(f'<div style="display:flex;gap:22px;align-items:center"><span class="yr" style="min-width:56px;background:var(--gold)">{i+1}</span><div><h3 style="font-size:30px">{n}</h3><p class="s">{d}</p></div></div>' for i, (n, d) in enumerate(locs))
slides.append(sec('map', f'''<div class="fadein" style="position:absolute;right:0;top:0;width:1004px;height:1080px;overflow:hidden;background:#CFE3E6;display:flex;align-items:center">
<div style="transform:scale(1.1156);transform-origin:0 50%;width:900px;height:776px">{svg}</div></div>
<div style="width:760px;margin-top:auto;margin-bottom:auto"><p class="k rise">Location</p><h2 class="rise d1">Where the projects are</h2>
<div class="rise d2" style="display:flex;flex-direction:column;gap:30px">{ls}</div></div>''', '',
'Pins are approximate. Map data © OpenStreetMap contributors (ODbL).', 'Map data © OpenStreetMap contributors (ODbL) · pins approximate', 'right:1060px'))

# 4 growth timeline
steps = [('2026', 'Etihad Rail', 'Passenger station opened at Al Yalayis, Jebel Ali'),
         ('2028', 'Palm Jebel Ali', 'Nakheel’s new island, next to Jebel Ali'),
         ('2032', 'Metro Gold Line', '42 km, AED 34bn, through the south'),
         ('2032', 'Al Maktoum Airport', 'Phase 1: 150m passengers a year')]
st = ''.join(f'''<div class="rise d{i+1}" style="display:flex;flex-direction:column;gap:16px">
<div style="display:flex;align-items:center;gap:0"><div style="width:26px;height:26px;border-radius:50%;background:var(--gold);border:5px solid #fff;flex:none"></div><div style="height:4px;flex:1;background:{'rgba(255,255,255,.35)' if i < 3 else 'transparent'}"></div></div>
<p class="num" style="color:#fff">{y}</p><h3>{t}</h3><p>{d}</p></div>''' for i, (y, t, d) in enumerate(steps))
slides.append(sec('growth', f'''<div class="bg" style="background-image:url({img('s_sky')});opacity:.18"></div>
<div style="position:relative"><p class="k rise">Dubai 2040 Urban Master Plan</p>
<h2 class="rise d1" style="max-width:1400px">Growth is moving south, towards our projects</h2>
<p class="rise d1" style="max-width:1300px">Downtown and Business Bay stay the prime core. The next wave of growth runs along Expo City, Al Maktoum Airport and Jebel Ali.</p></div>
<div style="position:relative;margin-top:auto;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:36px">{st}</div>''', 'sea',
'Sources: Dubai Media Office (2040 plan; DWC April 2024; Gold Line April 2026), Etihad Rail (Sep 2026), Nakheel.', 'Sources: Dubai Media Office, RTA, Etihad Rail, Nakheel'))

# 4b buying in the UAE
own = [('0%', 'No tax on rent or resale', 'No annual property tax, no capital-gains tax and no income tax on rent for individuals.'),
       ('10 yrs', 'Golden Visa', 'Property worth AED 2M or more can qualify the owner for a 10-year residence visa.'),
       ('100%', 'Freehold ownership', 'All four projects are in freehold areas open to every nationality.'),
       ('Escrow', 'Payments protected', 'Off-plan payments go into a government-regulated escrow account, released as construction progresses.')]
ow = ''.join(f'''<div class="card rise d{i+1}" style="background:var(--sand);padding:44px 40px;display:flex;flex-direction:column;gap:18px">
<p class="num" style="color:var(--gold)">{a}</p><h3>{b}</h3><p style="font-size:25px">{c}</p></div>''' for i, (a, b, c) in enumerate(own))
slides.append(sec('ownership', f'''<p class="k rise">Buying in the UAE</p><h2 class="rise d1">What every buyer gets</h2>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px;margin-top:20px">{ow}</div>
<div class="ph fadein" style="left:96px;top:720px;width:1728px;height:250px;border-radius:18px;background-image:url({img('w_aerial')});background-position:center 60%"></div>''', '',
'Golden Visa: AED 2M+ property, off-plan from approved developers can qualify; final approval rests with the immigration authority. Escrow: Dubai Law 8 of 2007; Abu Dhabi Law 3 of 2015.',
'Sources: UAE Ministry of Finance; ICP and GDRFA (Golden Visa); Dubai Land Department; Abu Dhabi DMT'))

# 5 developers
devs = [('imkan', 'IMKAN', 'Naseem AlJurf', 'Abu Dhabi developer of the AlJurf master community.'),
        ('aldar', 'Aldar × Dubai Holding', 'The Wilds Residences', 'Abu Dhabi’s largest listed developer, with Dubai’s government investment group.'),
        ('samana', 'SAMANA', 'Downtown One · South Haven 2', 'Dubai developer known for long post-handover payment plans.')]
dv = ''.join(f'''<div class="card rise d{i+1}" style="padding:48px;display:flex;flex-direction:column;gap:20px">
<div style="height:120px;display:flex;align-items:center"><img src="/_blob/{LOGO[k]}" alt="{n} logo" style="max-height:110px;max-width:300px"></div>
<h3>{n}</h3><span class="pill sea" style="align-self:flex-start">{p}</span><p>{d}</p></div>''' for i, (k, n, p, d) in enumerate(devs))
slides.append(sec('developers', f'''<p class="k rise">Developers</p><h2 class="rise d1">Who builds each project</h2>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px;margin-top:30px">{dv}</div>''', 'sand',
'For SAMANA, check the delivery record on past projects (Dubai Land Department) because both of its projects carry long plans.'))

# per project
def area(id, ph, kick, title, today, coming, note, src):
    t = ''.join(f'<li><span class="dot"></span><span>{x}</span></li>' for x in today)
    c = ''.join(f'<div style="display:flex;gap:22px;align-items:flex-start"><span class="yr{" soft" if y[0] not in "12" else ""}">{y}</span><p style="margin-top:2px">{x}</p></div>' for y, x in coming)
    return sec(id, f'''<div class="ph fadein" style="left:0;top:0;width:700px;height:1080px;background-image:url({img(ph)})"></div>
<div style="margin-left:660px;margin-top:auto;margin-bottom:auto"><p class="k rise">{kick}</p><h2 class="rise d1" style="font-size:54px">{title}</h2>
<div style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:56px">
<div class="rise d2"><h3 style="margin-bottom:24px">Today</h3><ul class="pts">{t}</ul></div>
<div class="rise d3"><h3 style="margin-bottom:24px">Coming next</h3><div style="display:flex;flex-direction:column;gap:22px">{c}</div></div></div>
{f'<p class="s rise d4" style="margin-top:36px">{note}</p>' if note else ''}</div>''', '', src, 'Sources: ' + src, 'left:756px')

def hero(id, ph, kick, name, facts, note, portrait=False, pos='center'):
    f = ''.join(f'<div><p class="s" style="color:rgba(255,255,255,.75)!important">{a}</p><p style="font:700 34px/1.2 \'Plus Jakarta Sans\',Arial;color:#fff;margin-top:6px">{b}</p></div>' for a, b in facts)
    if portrait:
        return sec(id, f'''<div class="ph fadein" style="right:0;top:0;width:820px;height:1080px;background-image:url({img(ph)});background-position:{pos}"></div>
<div style="width:880px;margin-top:auto;margin-bottom:20px"><p class="k rise">{kick}</p><h1 class="rise d1" style="color:#fff">{name}</h1>
<div class="rise d2" style="display:grid;grid-template-columns:1fr 1fr;gap:36px 40px;margin-top:56px">{f}</div></div>''', 'sea', note)
    return sec(id, f'''<div class="bg fadein" style="background-image:url({img(ph)});background-position:{pos}"></div><div class="shadeb"></div>
<div style="position:relative;margin-top:auto"><p class="k rise" style="display:inline-block;color:#F1D9A8;background:rgba(8,32,37,.62);padding:6px 16px;border-radius:8px">{kick}</p><h1 class="rise d1" style="color:#fff">{name}</h1>
<div class="rise d2" style="display:grid;grid-template-columns:repeat({len(facts)},minmax(0,1fr));gap:40px;margin-top:44px;padding-top:28px;border-top:1px solid rgba(255,255,255,.35)">{f}</div></div>''', 'dark', note)

def gallery(id, kick, title, big, small, pills, note):
    sm = ''.join(f'<div class="ph" style="left:{1036 + (i % 2) * 404}px;top:{254 + (i // 2) * 330}px;width:388px;height:314px;border-radius:18px;background-image:url({img(k)})"><span class="pill ghost cap" style="height:44px;font-size:21px;padding:0 18px;background:rgba(8,32,37,.55)">{c}</span></div>' for i, (k, c) in enumerate(small))
    p = ''.join(f'<span class="pill">{x}</span>' for x in pills)
    return sec(id, f'''<p class="k rise">{kick}</p><h2 class="rise d1" style="margin-bottom:0">{title}</h2>
<div class="ph fadein" style="left:96px;top:254px;width:924px;height:644px;border-radius:18px;background-image:url({img(big[0])})"><span class="pill ghost cap" style="background:rgba(8,32,37,.55)">{big[1]}</span></div>{sm}
<div class="pills rise d2" style="position:absolute;left:96px;top:918px;right:96px;flex-wrap:nowrap;overflow:hidden">{p}</div>''', '', note)

def why(id, ph, kick, title, reasons, comp, bar, barnote, best, watch, src):
    r = ''.join(f'<div class="rise d{min(i+1,4)}" style="display:flex;gap:20px"><span class="yr" style="min-width:52px;height:44px;background:var(--gold)">{i+1}</span><div><h3 style="font-size:30px">{a}</h3><p class="s" style="color:var(--body)!important;font-size:24px!important;margin-top:4px">{b}</p></div></div>' for i, (a, b) in enumerate(reasons))
    b = ''.join(f'<div class="{c}" style="width:{w}%">{t}</div>' for c, w, t in bar)
    return sec(id, f'''<div class="ph fadein" style="right:0;top:0;width:560px;height:1080px;background-image:url({img(ph)})"></div>
<div style="width:1140px;margin-top:auto;margin-bottom:auto"><p class="k rise">{kick}</p><h2 class="rise d1" style="font-size:54px;margin-bottom:34px">{title}</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:30px 44px">{r}</div>
<div class="card rise d3" style="background:var(--sand);margin-top:40px;padding:30px 34px;display:flex;flex-direction:column;gap:18px">
<div style="display:flex;justify-content:space-between;align-items:center"><h3 style="font-size:28px">Payment plan</h3><span class="pill sea">Completion: {comp}</span></div>
<div class="bar">{b}</div><p class="s">{barnote}</p></div>
<div class="rise d4" style="display:flex;gap:28px;margin-top:26px;align-items:center"><span class="pill gold">Best for: {best}</span><p class="s" style="color:var(--body)!important">Watch: {watch}</p></div></div>''', '', src, 'Sources: ' + src, 'right:656px')



def naseemdev():
    items = [('n_sea', 'A beach-access community', 'Crystal-clear sea water, rare anywhere on the UAE coast.'),
             ('n_walk', 'The only apartments among villas', 'Everything around is villas: scarce supply, premium address.'),
             (None, 'Next to SHA Emirates', 'The first SHA in the UAE and the Middle East: SHA Longevity and the famous SHA clinic.'),
             ('n_living', 'Sea views and villa views', 'Apartments look over the sea or the community, the views people want to live with.')]
    c = ''
    for i, (k, t, d) in enumerate(items):
        if k:
            c += f'''<div class="card rise d{i+1}" style="display:flex;overflow:hidden;height:330px"><div style="width:340px;flex:none;background:url({img(k)}) center/cover"></div>
<div style="padding:34px 36px;display:flex;flex-direction:column;gap:14px;justify-content:center"><h3 style="font-size:32px">{t}</h3><p style="font-size:26px">{d}</p></div></div>'''
        else:
            c += f'''<div class="card rise d{i+1}" style="display:flex;overflow:hidden;height:330px;background:var(--sea)"><div style="width:340px;flex:none;display:flex;align-items:center;justify-content:center;background:#0A3D46"><span style="font:800 88px/1 'Plus Jakarta Sans',Arial;color:#F1D9A8;letter-spacing:.06em">SHA</span></div>
<div style="padding:34px 36px;display:flex;flex-direction:column;gap:14px;justify-content:center"><h3 style="font-size:32px;color:#fff">{t}</h3><p style="font-size:26px;color:#E4EEEF">{d}</p></div></div>'''
    return sec('naseem-dev', f'''<p class="k rise">Naseem AlJurf · What makes it special</p><h2 class="rise d1" style="margin-bottom:36px">Beach, wellness and views in a villa community</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px">{c}</div>''', 'sand', 'Naseem is the only apartment project in its villa community. SHA Emirates is the first SHA wellness resort in the UAE and the Middle East.')

def wildsdev():
    left = [('Government-backed land', 'Dubai Holding, the Dubai government’s investment arm, brings the land.'),
            ('Proven delivery', 'Aldar, Abu Dhabi’s largest listed developer.'),
            ('Infrastructure follows', 'Roads, schools and parks planned in.'),
            ('Brand premium at resale', 'Buyers pay more for trusted names.')]
    right = [('Scarce supply', 'Mostly villas, so few apartments.'),
             ('Villa lifestyle, apartment price', 'Same parks, trails and school.'),
             ('Value follows the villas', 'A premium address lifts apartments too.'),
             ('Family tenants', 'Families who want the community.')]
    def card(ph, logo, kick, t, rows, d):
        r = ''.join(f'<li><span class="dot"></span><span><b>{a}.</b> {b}</span></li>' for a, b in rows)
        top = (f'<div style="height:150px;background:url({img(ph)}) center/cover;position:relative">' +
               (f'<span style="position:absolute;left:24px;bottom:-34px;background:#fff;border-radius:14px;padding:10px 18px;box-shadow:0 4px 14px rgba(0,0,0,.12)"><img src="/_blob/{LOGO[logo]}" alt="" style="height:48px;display:block"></span>' if logo else '') + '</div>')
        return f'<div class="card rise {d}" style="overflow:hidden;display:flex;flex-direction:column">{top}<div style="padding:{50 if logo else 34}px 40px 36px"><p class="k" style="margin-bottom:8px">{kick}</p><h3 style="margin-bottom:22px">{t}</h3><ul class="pts" style="gap:12px;font-size:26px">{r}</ul></div></div>'
    body = f'''<p class="k rise">The Wilds · Developer and community</p><h2 class="rise d1" style="margin-bottom:30px">Why The Wilds gains value</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px">{card('w_view', 'aldar', 'Aldar × Dubai Holding', 'Why this partnership drives capital growth', left, 'd2')}{card('w_aerial', None, 'An apartment in a villa community', 'Why owning one holds its value', right, 'd3')}</div>'''
    return sec('wilds-dev', body, 'sand', 'Aldar builds and sells; Dubai Holding brings the land and the Dubai government backing. The Wilds master community is mostly villas and townhouses, with The Wilds Residences as its apartments.')

slides += [
 area('area-aljurf', 'n_beach', 'Project 1 · The area', 'AlJurf: a quiet coast between two capitals',
      ['1.6 km of coastline, 360 hectares', '30 min to Zayed Intl and DWC airports', 'AlJurf Gardens phase 1 already handed over'],
      [('2026', 'SHA Emirates, the world’s largest SHA wellness resort'), ('2028', 'Jacob & Co Beachfront Living, AED 4.7bn'), ('2028+', 'ORA’s BAYN next door, about AED 30bn')],
      'AlJurf is delivered in phases, so there is no single “finished” date.', 'IMKAN; Ohana / Jacob & Co; ORA Developers'),
 hero('naseem-a', 'n_canal', 'Project 1 · IMKAN', 'Naseem AlJurf',
      [('Completion', 'Q2–Q3 2028'), ('Price per sq ft', '≈ AED 1,540'), ('Payment plan', '40 / 60'), ('Community', 'Beach access'), ('Location', 'Dubai ↔ Abu Dhabi')],
      'Beachfront community inside AlJurf. Release 1 sold out. Source: IMKAN brochure and website.'),
 gallery('naseem-g', 'Naseem AlJurf · Life there', 'Beach, marina and canal living', ('n_aerial', 'Canal and beachfront master plan'),
      [('n_villa', 'Villas'), ('n_apt2', 'Low-rise apartments'), ('n_lobby', 'Lobby'), ('n_living', 'Apartment living')],
      ['Private beach', 'Private marina', '4.3 km canal', 'Ghazal Park', 'Naseem Plaza', 'Next to SHA Emirates'], 'Facilities from the IMKAN brochure.'),
 naseemdev(),
 why('naseem-b', 'n_villa2', 'Naseem AlJurf · Why invest', 'Why Naseem works as an investment',
      [('Beach-access community', 'Private beach, marina and canal'), ('Easy to reach', 'Quick drive to Dubai and Abu Dhabi'), ('World-class wellness', 'Next to the world’s largest SHA resort'), ('Ready first', 'Keys from Q2–Q3 2028')],
      'Q2–Q3 2028', [('b1', 40, '40% during construction'), ('b3', 60, '60% at handover')], '40% while it is built, 60% at keys; nothing after keys.',
      'rent and hold', '60% due at keys', 'IMKAN brochure and website'),

 hero('wilds-a', 'w_stream', 'Project 2 · Aldar × Dubai Holding', 'The Wilds Residences',
      [('Completion', 'June 2030'), ('Price per sq ft', '≈ AED 1,590'), ('Payment plan', '50 / 50'), ('Homes', '1–3 BR and duplexes'), ('Offer', '2% off · no DLD fees')],
      'Nature-led district around a Central Park. Promotion: DLD fee waiver, 2% rebate at handover, service-charge waiver, subject to availability, non-binding until SPA.'),
 area('area-wilds', 'w_aerial', 'Project 2 · The area', 'South Dubai’s green belt, next to Al Barari',
      ['Next to Al Barari and Majan', 'On the E311: 25 min to DXB and Dubai Mall', 'About 13 off-plan projects under way in Majan'],
      [('2032', 'Metro Gold Line, passing close to The Wilds'), ('Now', 'Meraas The Acres under construction'), ('Now', 'Meraki’s The Haven in Majan')],
      '', 'RTA / Dubai Media Office; Meraas; Meraki Developers'),
 gallery('wilds-g', 'The Wilds · Life there', 'A district built around nature', ('w_pool', 'Lagoon pool'),
      [('w_path', 'Nature trails'), ('w_spa', 'Spa'), ('w_view', 'Park views'), ('w_lobby', 'Residents’ lobby')],
      ['Central Park', 'Padel and tennis', 'Cycle track', 'School', 'Organic market', 'Cinema and co-working'], 'Facilities from the Aldar brochure.'),
 wildsdev(),
 why('wilds-b', 'w_tower', 'The Wilds · Why invest', 'Why The Wilds works as an investment',
      [('Blue-chip developers', 'Aldar with Dubai Holding'), ('Rare concept', 'A whole district around nature'), ('Metro on the way', 'Gold Line close by from 2032'), ('Aldar offer', '2% discount, no DLD fees')],
      'June 2030', [('b1', 50, '50% during construction'), ('b3', 50, '50% at handover')], '10% booking, instalments to 2029, then 50% at keys.',
      'capital growth', 'half the price is due in 2030', 'Aldar brochure; Aldar promotions sheet, Nov 2026'),

 area('area-jebelali', 'd_tower', 'Project 3 · The area', 'Jebel Ali: where port, jobs and rail meet',
      ['Metro Red Line runs here today', 'JAFZA, one of Dubai’s biggest job hubs', 'Etihad Rail passenger station, open since Sep 2026'],
      [('2026', 'Jebel Ali Village: 892 homes handing over'), ('2028', 'Palm Jebel Ali, Nakheel'), ('2032', 'Metro Gold Line reaches Jebel Ali')],
      '', 'RTA; Etihad Rail; Nakheel'),
 hero('dt1-a', 'd_hero', 'Project 3 · SAMANA', 'SAMANA Downtown One',
      [('Completion', 'Dec 2029'), ('Payment plan', 'Over 80 months'), ('Price per sq ft', '≈ AED 1,640'), ('Homes', 'Studios, 1–2 BR')],
      'Downtown Jebel Ali (Jabal Ali Industrial 2), by Sheikh Zayed Road and the Red Line. Source: SAMANA brochure and factbook.', portrait=True, pos='center 30%'),
 gallery('dt1-g', 'Downtown One · Life there', 'Resort amenities in a city tower', ('d_pool', 'Pool deck'),
      [('d_lobby', 'Lobby'), ('d_living', 'Smart homes'), ('d_gym', 'Fitness studio'), ('d_golf', 'Golf simulator')],
      ['Kids’ and splash pools', 'Outdoor cinema', 'Mini golf', 'Yoga lawn', 'Metro 5–10 min'], 'Facilities from the SAMANA brochure.'),
 why('dt1-b', 'd_street', 'Downtown One · Why invest', 'Why Downtown One works as an investment',
      [('80-month plan', '1% a month, also after keys'), ('Connected', 'Sheikh Zayed Road and Metro'), ('Tenant demand', 'Next to JAFZA’s workforce'), ('Amenity-rich', 'Pools, cinema, golf simulator')],
      'Dec 2029', [('b1', 20, '20%'), ('b2', 35, '35% monthly to keys'), ('b3', 45, '≈45% monthly after keys')], '10% + 5% + 5%, then 1% a month for 80 months.',
      'long-term rental', 'payments run years after keys', 'SAMANA Downtown One factbook'),

 area('area-dubaisouth', 's_aerial', 'Project 4 · The area', 'Dubai South: the city’s next airport district',
      ['Al Maktoum Airport (DWC) already operating', '7,306 off-plan apartment sales in H1 2026', 'Emaar South and South Bay handing over homes'],
      [('2028', 'Hayat, AED 2bn, first phases'), ('2032', 'DWC becomes Dubai’s main airport'), ('Now', 'Meraki’s Celeste launched')],
      '', 'Dubai Media Office; Dubai South Properties; Gulf News; Meraki'),
 hero('sh2-a', 's_day', 'Project 4 · SAMANA', 'SAMANA South Haven 2',
      [('Completion', 'To be confirmed'), ('Price per sq ft', '≈ AED 1,240'), ('Payment plan', 'Over 80 months'), ('Homes', 'Studios, 1–2 BR'), ('Style', 'Resort-style living')],
      'The brochure’s “8%+ returns” is a marketing claim and is not used. Completion date to be confirmed with SAMANA.'),
 gallery('sh2-g', 'South Haven 2 · Life there', 'Resort living at a mid-market price', ('s_night', 'Pool deck'),
      [('s_front', 'Arrival'), ('s_lobby', 'Lobby'), ('s_bed', 'Bedroom'), ('s_aerial', 'Dubai South setting')],
      ['Adult and kids’ pools', 'Rooftop gym', 'Steam and sauna', 'Outdoor cinema', 'Co-working'], 'Facilities from the SAMANA brochure.'),
 why('sh2-b', 's_front', 'South Haven 2 · Why invest', 'Why South Haven 2 works as an investment',
      [('Growth corridor', 'Next to Dubai’s future main airport'), ('Smallest ticket', 'Studios and one-bedrooms'), ('Rental appeal', 'Resort amenities for tenants'), ('Early in the cycle', 'Room to grow with the area')],
      'TBC', [('b1', 100, 'Spread over 80 months')], 'Long monthly instalments from SAMANA.',
      'rental yield', 'heavy new supply in Dubai South', 'SAMANA South Haven 2 brochure'),
]

# comparison
heads = [('n_canal', 'Naseem AlJurf'), ('w_tower', 'The Wilds'), ('d_street', 'Downtown One'), ('s_day', 'South Haven 2')]
rows = [('Completion', ['Q2–Q3 2028', 'June 2030', 'Dec 2029', 'TBC']), ('Payment plan', ['40/60', '50/50', '80 months', '80 months']), ('Price per sq ft', ['≈ AED 1,540', '≈ AED 1,590', '≈ AED 1,640', '≈ AED 1,240']),
        ('Best for', ['Rent and hold', 'Capital growth', 'Long-term rental', 'Rental yield']),
        ('Strongest point', ['Beach access, near SHA', 'Brand, concept, 2% off', 'Easy plan, Metro', 'Small ticket, long plan']),
        ('Watch', ['Small rental market', 'Big final payment', 'Long payment tail', 'New supply'])]
th = '<tr><th></th>' + ''.join(f'<td class="h"><div style="height:150px;border-radius:14px;background:url({img(k)}) center/cover;margin-bottom:16px"></div>{n}</td>' for k, n in heads) + '</tr>'
tr = ''.join(f'<tr><th>{a}</th>' + ''.join(f'<td>{x}</td>' for x in v) + '</tr>' for a, v in rows)
slides.append(sec('compare', f'<p class="k rise">Side by side</p><h2 class="rise d1" style="margin-bottom:24px">The four projects at a glance</h2><table class="t rise d2">{th}{tr}</table>', '',
'Each project wins on a different line: Naseem on timing, The Wilds on quality and growth, Downtown One on the plan, South Haven 2 on ticket size.', 'Price per sq ft: indicative, from developer offers and listings, Dec 2026'))

# payment rhythm
pay = [('Naseem AlJurf', 'Q2–Q3 2028', [('b1', 40, '40% construction'), ('b3', 60, '60% at keys')], 'Fully paid at keys, 2028'),
       ('The Wilds', 'June 2030', [('b1', 50, '50% construction'), ('b3', 50, '50% at keys')], 'One big payment in 2030'),
       ('Downtown One', 'Dec 2029', [('b1', 20, '20%'), ('b2', 35, '35% to keys'), ('b3', 45, '≈45% after keys')], '80 months, 1% a month'),
       ('South Haven 2', 'TBC', [('b1', 100, 'Spread over 80 months')], 'Small monthly amounts')]
pr = ''.join(f'''<div class="rise d{i+1}" style="display:grid;grid-template-columns:330px minmax(0,1fr) 400px;gap:36px;align-items:center">
<div><h3 style="font-size:30px">{n}</h3><p class="s">Completion {c}</p></div><div class="bar" style="height:72px">{''.join(f'<div class="{k}" style="width:{w}%">{t}</div>' for k, w, t in b)}</div><p style="font-size:26px">{x}</p></div>''' for i, (n, c, b, x) in enumerate(pay))
slides.append(sec('cash', f'''<p class="k rise">When you pay</p><h2 class="rise d1">Four very different payment rhythms</h2>
<div style="display:flex;flex-direction:column;gap:44px;margin-top:10px">{pr}</div>
<div class="card rise d4" style="margin-top:56px;padding:30px 36px;display:flex;flex-direction:column;gap:20px"><h3 style="font-size:28px">Government fees on top of the price</h3>
<div class="pills">{''.join(f'<span class="pill">{x}</span>' for x in ['Naseem AlJurf · 2% registration', 'The Wilds · no DLD fee (Aldar offer)', 'Downtown One · 4% DLD', 'South Haven 2 · 4% DLD'])}</div></div>''', 'sand',
'Cash for keys in 2028 fits Naseem. A planned 2030 payment fits The Wilds. A steady monthly income fits Downtown One or South Haven 2.'))

# recommendation by budget or goal
bud = [('Can pay in full by 2028', 'Naseem AlJurf'), ('Can plan a large payment in 2030', 'The Wilds'),
       ('Steady monthly income', 'Downtown One · South Haven 2'), ('Smallest budget', 'South Haven 2')]
goal = [('Capital growth', 'The Wilds'), ('Rental income', 'South Haven 2 · Downtown One'),
        ('Keys soon or a beach home', 'Naseem AlJurf'), ('Long-term hold', 'Downtown One · Naseem')]
def col(t, rows, d):
    r = ''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;gap:24px;padding:20px 0;border-top:1px solid var(--line)"><p style="font-size:27px;color:var(--ink)">{a}</p><span class="pill sea" style="flex:none">{b}</span></div>' for a, b in rows)
    return f'<div class="card rise {d}" style="padding:36px 40px 16px"><h3 style="margin-bottom:18px">{t}</h3>{r}</div>'
slides.append(sec('recommend', f'''<p class="k rise">Our recommendation</p><h2 class="rise d1" style="margin-bottom:16px">Your budget and goal decide the right project</h2>
<p class="rise d1" style="margin-bottom:36px">We choose together in the meeting, starting from your situation.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px">{col('By budget and cash flow', bud, 'd2')}{col('By investment goal', goal, 'd3')}</div>''', 'sand',
'Agree the client’s budget, cash flow and main goal in the meeting, then pick the matching row.', 'Yazan Al Jalamneh · Expora Realty · 050 500 4472'))

# closing contact slide
slides.append(sec('contact', f'''<div class="bg fadein" style="background-image:url({img('n_beach')})"></div>
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,32,37,.92) 0%,rgba(8,32,37,.78) 48%,rgba(8,32,37,.1) 80%)"></div>
<div style="position:relative;margin-top:auto;margin-bottom:auto;max-width:1000px">
<p class="k rise" style="color:#F1D9A8">Thank you</p>
<h1 class="rise d1" style="color:#fff;font-size:96px">Let’s find the right project for you</h1>
<div class="rise d2" style="margin-top:64px;padding-top:40px;border-top:1px solid rgba(255,255,255,.3);display:flex;flex-direction:column;gap:14px">
<p style="font:700 52px/1.1 'Plus Jakarta Sans',Arial;color:#fff">Yazan Al Jalamneh</p>
<p style="font:600 32px/1.3 'Plus Jakarta Sans',Arial;color:#F1D9A8">Expora Realty</p>
<div style="display:inline-flex;align-self:flex-start;align-items:center;gap:18px;margin-top:26px;background:#fff;border-radius:44px;padding:18px 36px 18px 22px">
<span style="width:52px;height:52px;border-radius:50%;background:var(--gold);display:flex;align-items:center;justify-content:center">
<svg width="26" height="26" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg></span>
<span style="font:700 40px/1 'Plus Jakarta Sans',Arial;color:#142629;letter-spacing:.01em">050 500 4472</span></div></div></div>''', 'dark',
'Closing slide with the advisor’s contact details.', 'Expora Realty · Private & confidential'))

# write
os.makedirs(P + 'slides', exist_ok=True)
for f in os.listdir(P + 'slides'):
    os.remove(P + 'slides/' + f)
order = []
for i, (id, h) in enumerate(slides, 1):
    order.append(id)
    open(P + f'slides/{id}.html', 'w').write(h.replace('{n}', f'{i:02d}'))
open(P + 'deck.css', 'w').write(CSS.strip() + '\n')
d = json.load(open(P + 'deck.json'))
d['order'] = order
d['title'] = 'UAE Real Estate Investment Proposal — December 2026'
d['faces'] = {'jakarta': {'family': 'Plus Jakarta Sans', 'href': 'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap'},
              'inter': {'family': 'Inter', 'href': 'https://fonts.googleapis.com/css2?family=Inter:wght@300..700&display=swap'}}
d['sections'] = {'s1': {'description': 'The selection, where it is, how Dubai is growing and who builds it.', 'start': 'cover'},
                 's2': {'description': 'Each project on four slides: its area, the project, life there, and why it works as an investment.', 'start': 'area-aljurf'},
                 's3': {'description': 'Side by side, payment rhythms, and a recommendation by budget or goal.', 'start': 'compare'}}
json.dump(d, open(P + 'deck.json', 'w'), ensure_ascii=False)
print(len(order), order)
