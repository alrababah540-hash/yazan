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
</div>''', 'dark', 'Four projects, all with developer availability today. Every number in this deck comes from developer documents or government announcements.', 'Private & confidential'))

# 2 overview
cards = [('n_canal', 'Naseem AlJurf', 'IMKAN · AlJurf, Abu Dhabi', 'End 2027', 'Keys and rent first'),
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
places = [(55, 716, 'Abu Dhabi', 'start', 69, 702, 'c'), (762, 89, 'Downtown Dubai', 'end', 748, 79, 'c'),
          (833, 41, 'DXB', 'end', 819, 49, 'a'), (674, 348, 'DWC', 'end', 658, 356, 'a'), (275, 748, 'Zayed Intl', 'start', 289, 756, 'a')]
pl = ''.join((f'<circle cx="{x}" cy="{y}" r="7" fill="#142629"/>' if t == 'c' else f'<rect x="{x-7}" y="{y-7}" width="14" height="14" fill="#142629" transform="rotate(45 {x} {y})"/>')
             + f'<text x="{tx}" y="{ty}" font-size="24" fill="#142629" text-anchor="{a}">{n}</text>' for x, y, n, a, tx, ty, t in places)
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
<div style="width:760px;margin-top:auto;margin-bottom:auto"><p class="k rise">Location</p><h2 class="rise d1">Where the four projects are</h2>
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
<h2 class="rise d1" style="max-width:1400px">Dubai is growing south, towards our projects</h2>
<p class="rise d1" style="max-width:1300px">Downtown and Business Bay stay the prime core. The next wave of growth runs along Expo City, Al Maktoum Airport and Jebel Ali.</p></div>
<div style="position:relative;margin-top:auto;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:36px">{st}</div>''', 'sea',
'Sources: Dubai Media Office (2040 plan; DWC April 2024; Gold Line April 2026), Etihad Rail (Sep 2026), Nakheel.', 'Sources: Dubai Media Office, RTA, Etihad Rail, Nakheel'))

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
<div style="position:relative;margin-top:auto"><p class="k rise">{kick}</p><h1 class="rise d1" style="color:#fff">{name}</h1>
<div class="rise d2" style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:40px;margin-top:44px;padding-top:28px;border-top:1px solid rgba(255,255,255,.35)">{f}</div></div>''', 'dark', note)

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

slides += [
 area('area-aljurf', 'n_beach', 'Project 1 · The area', 'AlJurf: a quiet coast between two capitals',
      ['1.6 km of coastline, 360 hectares', '30 min to Zayed Intl and DWC airports', 'AlJurf Gardens phase 1 already handed over'],
      [('2026', 'SHA Emirates wellness resort opens'), ('2028', 'Jacob & Co Beachfront Living, AED 4.7bn'), ('2028+', 'ORA’s BAYN next door, about AED 30bn')],
      'AlJurf is delivered in phases, so there is no single “finished” date.', 'IMKAN; Ohana / Jacob & Co; ORA Developers'),
 hero('naseem-a', 'n_canal', 'Project 1 · IMKAN', 'Naseem AlJurf',
      [('Completion', 'End 2027'), ('Payment plan', '60 / 40'), ('Homes', 'Apartments to villas'), ('Availability', 'Release 2 on sale')],
      'Beachfront community inside AlJurf. Release 1 sold out. Source: IMKAN brochure and website.'),
 gallery('naseem-g', 'Naseem AlJurf · Life there', 'Beach, marina and canal living', ('n_aerial', 'Canal and beachfront master plan'),
      [('n_villa', 'Villas'), ('n_apt2', 'Low-rise apartments'), ('n_lobby', 'Lobby'), ('n_living', 'Apartment living')],
      ['Private beach', 'Private marina', '4.3 km canal', 'Ghazal Park', 'Naseem Plaza', 'SHA Wellness nearby'], 'Facilities from the IMKAN brochure.'),
 why('naseem-b', 'n_villa2', 'Naseem AlJurf · Why invest', 'Why Naseem works as an investment',
      [('Ready first', 'Keys in 2027, rent from 2028'), ('Rare beachfront', 'Beach, marina and canal frontage'), ('Between two capitals', 'Three airports within 45 min'), ('Proven demand', 'Release 1 sold out')],
      'End 2027', [('b1', 60, '60% during construction'), ('b3', 40, '40% at handover')], 'Fully paid by handover; nothing after keys.',
      'rent and hold', 'small rental market, 40% due at keys', 'IMKAN brochure and website'),

 area('area-wilds', 'w_aerial', 'Project 2 · The area', 'South Dubai’s green belt, next to Al Barari',
      ['Next to Al Barari and Majan', 'On the E311: 25 min to DXB and Dubai Mall', 'About 13 off-plan projects under way in Majan'],
      [('2032', 'Metro Gold Line, passing close to The Wilds'), ('Now', 'Meraas The Acres under construction'), ('Now', 'Meraki’s The Haven in Majan')],
      '', 'RTA / Dubai Media Office; Meraas; Meraki Developers'),
 hero('wilds-a', 'w_stream', 'Project 2 · Aldar × Dubai Holding', 'The Wilds Residences',
      [('Completion', 'June 2030'), ('Payment plan', '50 / 50'), ('Homes', '1–3 BR and duplexes'), ('Offer', 'Aldar promotion')],
      'Nature-led district around a Central Park. Promotion: DLD fee waiver, 2% rebate at handover, service-charge waiver, subject to availability, non-binding until SPA.'),
 gallery('wilds-g', 'The Wilds · Life there', 'A district built around nature', ('w_pool', 'Lagoon pool'),
      [('w_path', 'Nature trails'), ('w_spa', 'Spa'), ('w_view', 'Park views'), ('w_lobby', 'Residents’ lobby')],
      ['Central Park', 'Padel and tennis', 'Cycle track', 'School', 'Organic market', 'Cinema and co-working'], 'Facilities from the Aldar brochure.'),
 why('wilds-b', 'w_tower', 'The Wilds · Why invest', 'Why The Wilds works as an investment',
      [('Blue-chip developers', 'Aldar with Dubai Holding'), ('Rare concept', 'A whole district around nature'), ('Metro on the way', 'Gold Line close by from 2032'), ('Aldar promotion', 'DLD waiver, 2% rebate')],
      'June 2030', [('b1', 50, '50% during construction'), ('b3', 50, '50% at handover')], '10% booking, instalments to 2029, then 50% at keys.',
      'capital growth', 'half the price is due in 2030', 'Aldar brochure; Aldar promotions sheet, Nov 2026'),

 area('area-jebelali', 'd_tower', 'Project 3 · The area', 'Jebel Ali: where port, jobs and rail meet',
      ['Metro Red Line runs here today', 'JAFZA, one of Dubai’s biggest job hubs', 'Etihad Rail passenger station, open since Sep 2026'],
      [('2026', 'Jebel Ali Village: 892 homes handing over'), ('2028', 'Palm Jebel Ali, Nakheel'), ('2032', 'Metro Gold Line reaches Jebel Ali')],
      '', 'RTA; Etihad Rail; Nakheel'),
 hero('dt1-a', 'd_hero', 'Project 3 · SAMANA', 'SAMANA Downtown One',
      [('Completion', 'Dec 2029'), ('Payment plan', '1% a month'), ('Homes', 'Studios, 1–2 BR'), ('Building', '20 floors, smart homes')],
      'Downtown Jebel Ali (Jabal Ali Industrial 2), by Sheikh Zayed Road and the Red Line. Source: SAMANA brochure and factbook.', portrait=True, pos='center 30%'),
 gallery('dt1-g', 'Downtown One · Life there', 'Resort amenities in a city tower', ('d_pool', 'Pool deck'),
      [('d_lobby', 'Lobby'), ('d_living', 'Smart homes'), ('d_gym', 'Fitness studio'), ('d_golf', 'Golf simulator')],
      ['Kids’ and splash pools', 'Outdoor cinema', 'Mini golf', 'Yoga lawn', 'Metro 5–10 min'], 'Facilities from the SAMANA brochure.'),
 why('dt1-b', 'd_street', 'Downtown One · Why invest', 'Why Downtown One works as an investment',
      [('Easy to carry', '1% a month, also after keys'), ('Connected', 'Sheikh Zayed Road and Metro'), ('Tenant demand', 'Next to JAFZA’s workforce'), ('Amenity-rich', 'Pools, cinema, golf simulator')],
      'Dec 2029', [('b1', 20, '20%'), ('b2', 35, '35% monthly to keys'), ('b3', 45, '≈45% monthly after keys')], '10% + 5% + 5%, then 1% a month for 80 months.',
      'long-term rental', 'payments run years after keys', 'SAMANA Downtown One factbook'),

 area('area-dubaisouth', 's_aerial', 'Project 4 · The area', 'Dubai South: the city’s next airport district',
      ['Al Maktoum Airport (DWC) already operating', '7,306 off-plan apartment sales in H1 2026', 'Emaar South and South Bay handing over homes'],
      [('2028', 'Hayat, AED 2bn, first phases'), ('2032', 'DWC becomes Dubai’s main airport'), ('Now', 'Meraki’s Celeste launched')],
      '', 'Dubai Media Office; Dubai South Properties; Gulf News; Meraki'),
 hero('sh2-a', 's_day', 'Project 4 · SAMANA', 'SAMANA South Haven 2',
      [('Completion', 'To be confirmed'), ('Payment plan', 'To be confirmed'), ('Homes', 'Studios, 1–2 BR'), ('Style', 'Resort-style living')],
      'The brochure’s “8%+ returns” is a marketing claim and is not used. Plan and completion to be confirmed with SAMANA.'),
 gallery('sh2-g', 'South Haven 2 · Life there', 'Resort living at a mid-market price', ('s_night', 'Pool deck'),
      [('s_front', 'Arrival'), ('s_lobby', 'Lobby'), ('s_bed', 'Bedroom'), ('s_aerial', 'Dubai South setting')],
      ['Adult and kids’ pools', 'Rooftop gym', 'Steam and sauna', 'Outdoor cinema', 'Co-working'], 'Facilities from the SAMANA brochure.'),
 why('sh2-b', 's_front', 'South Haven 2 · Why invest', 'Why South Haven 2 works as an investment',
      [('Growth corridor', 'Next to Dubai’s future main airport'), ('Smallest ticket', 'Studios and one-bedrooms'), ('Rental appeal', 'Resort amenities for tenants'), ('Early in the cycle', 'Room to grow with the area')],
      'TBC', [('b3', 100, 'Plan to be confirmed by SAMANA')], 'SAMANA usually offers a long monthly plan.',
      'rental yield', 'heavy new supply in Dubai South', 'SAMANA South Haven 2 brochure'),
]

# comparison
heads = [('n_canal', 'Naseem AlJurf'), ('w_tower', 'The Wilds'), ('d_street', 'Downtown One'), ('s_day', 'South Haven 2')]
rows = [('Completion', ['End 2027', 'June 2030', 'Dec 2029', 'TBC']), ('Payment plan', ['60/40', '50/50', '1% a month', 'TBC']),
        ('Best for', ['Rent and hold', 'Capital growth', 'Long-term rental', 'Rental yield']),
        ('Strongest point', ['Ready first, beachfront', 'Brand and concept', 'Easy plan, Metro', 'Small ticket']),
        ('Watch', ['Small rental market', 'Big final payment', 'Long payment tail', 'New supply'])]
th = '<tr><th></th>' + ''.join(f'<td class="h"><div style="height:150px;border-radius:14px;background:url({img(k)}) center/cover;margin-bottom:16px"></div>{n}</td>' for k, n in heads) + '</tr>'
tr = ''.join(f'<tr><th>{a}</th>' + ''.join(f'<td>{x}</td>' for x in v) + '</tr>' for a, v in rows)
slides.append(sec('compare', f'<p class="k rise">Side by side</p><h2 class="rise d1" style="margin-bottom:24px">The four projects at a glance</h2><table class="t rise d2">{th}{tr}</table>', '',
'Each project wins on a different line: Naseem on timing, The Wilds on quality and growth, Downtown One on the plan, South Haven 2 on ticket size.'))

# payment rhythm
pay = [('Naseem AlJurf', 'End 2027', [('b1', 60, '60% construction'), ('b3', 40, '40% at keys')], 'Fully paid at keys'),
       ('The Wilds', 'June 2030', [('b1', 50, '50% construction'), ('b3', 50, '50% at keys')], 'One big payment in 2030'),
       ('Downtown One', 'Dec 2029', [('b1', 20, '20%'), ('b2', 35, '35% to keys'), ('b3', 45, '≈45% after keys')], 'Small monthly amounts for years'),
       ('South Haven 2', 'TBC', [('b3', 100, 'To be confirmed by SAMANA')], 'Expected long monthly plan')]
pr = ''.join(f'''<div class="rise d{i+1}" style="display:grid;grid-template-columns:330px minmax(0,1fr) 400px;gap:36px;align-items:center">
<div><h3 style="font-size:30px">{n}</h3><p class="s">Completion {c}</p></div><div class="bar" style="height:72px">{''.join(f'<div class="{k}" style="width:{w}%">{t}</div>' for k, w, t in b)}</div><p style="font-size:26px">{x}</p></div>''' for i, (n, c, b, x) in enumerate(pay))
slides.append(sec('cash', f'''<p class="k rise">When you pay</p><h2 class="rise d1">Four very different payment rhythms</h2>
<div style="display:flex;flex-direction:column;gap:44px;margin-top:10px">{pr}</div>''', 'sand',
'Cash now fits Naseem. A planned 2030 payment fits The Wilds. A steady monthly income fits Downtown One or South Haven 2.'))

# fit
fit = [('n_villa', '“I want keys and rent soon, and can pay in full within a year.”', 'Naseem AlJurf'),
       ('w_path', '“I want growth, can wait until 2030 and fund a big final payment.”', 'The Wilds Residences'),
       ('d_living', '“I prefer small monthly payments over several years.”', 'SAMANA Downtown One'),
       ('s_bed', '“I want the smallest budget and steady rent.”', 'SAMANA South Haven 2')]
ft = ''.join(f'''<div class="card rise d{i+1}" style="display:flex;overflow:hidden;height:300px">
<div style="width:300px;flex:none;background:url({img(k)}) center/cover"></div>
<div style="padding:32px 36px;display:flex;flex-direction:column;justify-content:space-between"><p style="font-size:28px;color:var(--ink)">{q}</p><span class="pill sea" style="align-self:flex-start">{n}</span></div></div>''' for i, (k, q, n) in enumerate(fit))
slides.append(sec('fit', f'''<p class="k rise">Which one is right for you</p><h2 class="rise d1">If this sounds like you…</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px">{ft}</div>''', 'sand', 'A guide to start the conversation, not personal financial advice.', 'A guide to start the conversation, not financial advice'))

# recommendation
alts = [('Payment in 2030 is a stretch', 'Naseem AlJurf'), ('Small budget', 'South Haven 2, once SAMANA confirms the plan'), ('Steady monthly income', 'Downtown One')]
al = ''.join(f'<div style="display:flex;flex-direction:column;gap:8px"><p class="s" style="color:rgba(255,255,255,.75)!important">{a}</p><p style="font:700 30px/1.25 \'Plus Jakarta Sans\',Arial;color:#fff">{b}</p></div>' for a, b in alts)
slides.append(sec('recommend', f'''<div class="bg fadein" style="background-image:url({img('w_view')})"></div><div class="shade"></div>
<div style="position:relative;max-width:1100px;margin-top:auto;margin-bottom:10px"><p class="k rise">Our recommendation</p>
<h1 class="rise d1" style="color:#fff;font-size:80px">Start with The Wilds</h1>
<p class="rise d2" style="font-size:32px;margin-top:20px;color:#E4EEEF">For a first-time investor who can fund the June 2030 handover payment.</p>
<div class="rise d3" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:36px;margin-top:52px;padding-top:28px;border-top:1px solid rgba(255,255,255,.35)">{al}</div></div>''', 'dark',
'Why The Wilds first: blue-chip developers, a rare concept and a promotion that lowers the cost of entry. If the 2030 payment cannot be shown, move to Naseem.', 'Subject to availability and plan confirmed with the developer'))

# next steps
nx = [('A 20-minute call', 'Your goal, the cash you have today and a comfortable monthly amount.'),
      ('We confirm with the developer', 'Availability, price, payment plan and any offer, in writing.'),
      ('Reserve and review', 'Booking paid into the developer’s escrow; we review the SPA with you.')]
nt = ''.join(f'<div class="rise d{i+1}" style="display:flex;flex-direction:column;gap:16px"><p class="num" style="color:var(--gold)">{i+1}</p><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(nx))
slides.append(sec('next', f'''<div class="ph fadein" style="right:0;top:0;width:640px;height:1080px;background-image:url({img('n_sea')})"></div>
<div style="width:1080px;margin-top:auto;margin-bottom:auto"><p class="k rise">Next step</p><h2 class="rise d1">From proposal to reservation in three steps</h2>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:44px;margin-top:20px">{nt}</div>
<div class="card rise d4" style="background:var(--sand);margin-top:72px;padding:36px 40px;display:flex;gap:60px;align-items:center">
<h3>[Advisor name]</h3><p>[Phone] · [Email]</p></div></div>''', '',
'Replace the bracketed contact details before sending. Prices and units are confirmed with the developer at booking.', 'Private & confidential · December 2026', 'right:736px'))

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
                 's3': {'description': 'Side by side, payment rhythms, who each project suits, the recommendation and next step.', 'start': 'compare'}}
json.dump(d, open(P + 'deck.json', 'w'), ensure_ascii=False)
print(len(order), order)
