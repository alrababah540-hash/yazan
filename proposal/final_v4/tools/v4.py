"""Builds the v4 deck: keeps v3 helpers, imagery and identity; rebuilds intelligence, unit, financial and appendix slides.
Every number comes from /home/user/yazan/proposal/model/results_v4.json."""
import json, os, re, html, datetime as dt

S = '/tmp/claude-0/s/086188888755/scratchpad/'
src = open(S + 'gen/v3.py').read().split('\n# write\n')[0]
g = {}
exec(src, g)
sec, area, hero, gallery, img, LOGO, CSS3, e = g['sec'], g['area'], g['hero'], g['gallery'], g['img'], g['LOGO'], g['CSS'], g['e']
V3 = dict(g['slides'])
P = g['P']
I = g['I']
R = json.load(open('/home/user/yazan/proposal/model/results_v4.json'))
N, W, D, H = R['naseem'], R['wilds'], R['dt1'], R['sh2']
PR = R['_promo']
KEYS = ['naseem', 'wilds', 'dt1', 'sh2']
COL = {'naseem': '#E2B964', 'wilds': '#86C9A6', 'dt1': '#72B4E3', 'sh2': '#E8917A'}
COLL = {'naseem': '#B07F1E', 'wilds': '#3D8A63', 'dt1': '#2F79AE', 'sh2': '#B8573F'}  # same hues, for light pages

def a(x):  # AED with thousands
    return f'{x:,.0f}'
def m(x):  # compact
    return f'{x/1e6:.2f}M' if abs(x) >= 1e6 else f'{x/1e3:,.0f}k'
def pc(x, d=1):
    return '—' if x is None else f'{x*100:.{d}f}%'
def mon(s):
    return dt.date.fromisoformat(s).strftime('%b %Y')

CSS = CSS3 + r"""
section.fin { background: #0E1F22; color: #fff; }
.fin h2, .fin h3 { color: #fff; }
.fin .k { color: #E2B964; }
.fin p { color: #D6E2E3; }
.fin .foot p { color: rgba(255,255,255,.6); }
.tn { font-variant-numeric: tabular-nums; }
table.ft { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
table.ft th, table.ft td { padding: 13px 16px; font-size: 23px; line-height: 1.25; text-align: right; border-bottom: 1px solid rgba(255,255,255,.14); color: #E9F0F0; }
table.ft th { font: 600 19px/1.25 'Inter', Arial, sans-serif; color: rgba(255,255,255,.6); text-transform: uppercase; letter-spacing: .04em; }
table.ft td:first-child, table.ft th:first-child { text-align: left; }
table.ft tr.hl td { color: #fff; font-weight: 700; }
table.ed { border-collapse: collapse; width: 100%; }
table.ed th, table.ed td { padding: 12px 16px; font-size: 21px; line-height: 1.3; text-align: left; vertical-align: top; color: var(--body); border-bottom: 1px solid var(--line); }
table.ed thead th { font: 700 24px/1.2 'Plus Jakarta Sans', Arial, sans-serif; color: var(--ink); border-bottom: 3px solid var(--sea); padding-bottom: 14px; }
table.ed tbody th { font: 600 18px/1.3 'Inter', Arial, sans-serif; color: var(--mute); text-transform: uppercase; letter-spacing: .04em; width: 230px; }
.tag { display: inline-block; font: 600 15px/1 'Inter', Arial, sans-serif; letter-spacing: .05em; text-transform: uppercase; padding: 6px 9px; border-radius: 5px; vertical-align: 3px; margin-right: 8px; white-space: nowrap; }
.t-tx { background: #DCEBDD; color: #22603A; } .t-q { background: #D8E8F2; color: #1D5779; } .t-ask { background: #F4E4C8; color: #8A5A0E; }
.t-dev { background: #E8E2F2; color: #4F3E78; } .t-gap { background: #F6D9D3; color: #8E3322; } .t-as { background: #E6E6E6; color: #4A4A4A; }
.t-rent { background: #D7EEEC; color: #1F625B; }
.st { display: inline-block; font: 700 16px/1 'Inter', Arial, sans-serif; letter-spacing: .05em; text-transform: uppercase; padding: 7px 10px; border-radius: 5px; }
.st.op { background: #2E7D4F; color: #fff; } .st.uc { background: #C08A2E; color: #fff; } .st.ap { background: #fff; color: #0D4C57; } .st.tg { background: rgba(255,255,255,.18); color: #fff; }
.rule { border-top: 2px solid var(--ink); padding-top: 14px; }
.lbl { font: 600 18px/1.3 'Inter', Arial, sans-serif; color: var(--mute); text-transform: uppercase; letter-spacing: .05em; }
.verdict { border-left: 6px solid var(--gold); padding: 6px 0 6px 24px; }
.ed-list { list-style: none; margin: 0; padding: 0; }
.ed-list li { font-size: 22px; line-height: 1.32; color: var(--body); padding: 9px 0; border-bottom: 1px solid var(--line); }
.ed-list li:last-child { border-bottom: 0; }
.ed-list li b { color: var(--ink); }
.ill { display: inline-block; background: #8E3322; color: #fff; font: 700 18px/1 'Inter', Arial, sans-serif; letter-spacing: .06em; text-transform: uppercase; padding: 9px 14px; border-radius: 6px; }
.qt { display: inline-block; background: #1D5779; color: #fff; font: 700 18px/1 'Inter', Arial, sans-serif; letter-spacing: .06em; text-transform: uppercase; padding: 9px 14px; border-radius: 6px; }
section.app { background: #FBFAF7; }
section.app h2 { font-size: 46px; margin-bottom: 22px; }
table.ap { border-collapse: collapse; width: 100%; }
table.ap th, table.ap td { padding: 8px 12px; font-size: 17px; line-height: 1.28; text-align: left; vertical-align: top; color: var(--body); border-bottom: 1px solid var(--line); }
table.ap thead th { font: 700 16px/1.2 'Inter', Arial, sans-serif; color: var(--ink); text-transform: uppercase; letter-spacing: .04em; border-bottom: 2px solid var(--ink); }
table.ap td b { color: var(--ink); }
table.ap.big th, table.ap.big td { font-size: 21px; padding: 12px 14px; }
table.ap.mid th, table.ap.mid td { font-size: 19px; padding: 9px 12px; }
"""

TAG = {'tx': ('t-tx', 'Transactions'), 'q': ('t-q', 'Quotation'), 'ask': ('t-ask', 'Asking price'), 'dev': ('t-dev', 'Developer'),
       'gap': ('t-gap', 'No evidence'), 'as': ('t-as', 'Assumption'), 'rent': ('t-rent', 'Rent contracts'), 'rd': ('t-rent', 'Rent data'), 'mk': ('t-dev', 'Market data')}
def tag(k):
    c, t = TAG[k]
    return f'<span class="tag {c}">{t}</span>'

S_ = {}  # id -> html

# ---------- 1 cover
S_['cover'] = sec('cover', f'''<div class="bg fadein" style="background-image:url({img('s_sky')})"></div><div class="shade"></div>
<div style="position:relative;margin-top:auto;margin-bottom:40px;max-width:1250px">
<p class="k rise" style="display:inline-block;color:#F1D9A8;background:rgba(8,32,37,.62);padding:6px 16px;border-radius:8px">Investment proposal · December 2026</p>
<h1 class="rise d1" style="color:#fff">Four Opportunities. One Informed Investment Decision.</h1>
<p class="rise d2" style="color:#E4EEEF;margin-top:28px;font-size:30px">Naseem AlJurf · The Wilds Residences · SAMANA Downtown One · SAMANA South Haven 2</p>
<p class="rise d3" style="color:#fff;margin-top:48px;font-size:28px"><b>Yazan Al Jalamneh</b> · Expora Realty · 050 500 4472</p>
</div>''', 'dark', 'Four advisor-selected projects. Prices, plans and returns are tested against quotations, transactions and stated assumptions; nothing in this deck is a guaranteed return.', 'Expora Realty · Private & confidential')[1]

# ---------- 2 executive summary
cols = [('naseem', 'Naseem AlJurf', 'n_canal'), ('wilds', 'The Wilds', 'w_tower'), ('dt1', 'Downtown One', 'd_street'), ('sh2', 'South Haven 2', 's_day')]
basis = {'naseem': tag('ask') + 'listing', 'wilds': tag('q') + 'Aldar offer', 'dt1': tag('q') + 'unit 1605', 'sh2': tag('ask') + 'illustrative'}
yev = {'naseem': tag('as') + 'none', 'wilds': tag('rd') + 'Majan', 'dt1': tag('rent') + 'district', 'sh2': tag('rd') + 'area avg'}
suit = {'naseem': 'Paying in full by 2028 for an early, finished coastal home',
        'wilds': 'Capital-growth buyer who can fund 50% at keys in 2030',
        'dt1': 'Buyer who prefers monthly payments that run past keys',
        'sh2': 'Smallest ticket, if SAMANA confirms price, plan and date'}
trade = {'naseem': '60% due at keys; no rental or resale evidence yet',
         'wilds': 'Largest single payment; priced above the Majan median',
         'dt1': 'Quoted 24% above district sales; rent covers ~25% of post-keys instalments',
         'sh2': 'Highest new supply; completion and plan unconfirmed'}
def hv(p):
    return {'naseem': 'Aug 2028 (dev: Q2–Q3)', 'wilds': 'Jun 2030', 'dt1': 'Dec 2029', 'sh2': 'Dec 2029 assumed'}[p]
rows = [('Unit studied', lambda k, p: f'{p["unit"].split(" (")[0].replace(", West Block", "").replace(" apartment", "")}<br><span class="s">{basis[k]}</span>'),
        ('Price · per sq ft', lambda k, p: f'<b class="tn">AED {m(p["price"])}</b> · {a(p["psf"])}'),
        ('Handover', lambda k, p: hv(k)),
        ('Cash today, incl. fees', lambda k, p: f'<span class="tn">AED {a(p["cash_today"])}</span>'),
        ('Paid by handover', lambda k, p: f'<span class="tn">AED {m(p["before_handover"] + p["at_handover"])}</span>'),
        ('Owed after handover', lambda k, p: ('None' if not p['after_handover'] else f'<span class="tn">AED {a(p["after_handover"])}</span> over {p["after_handover_years"]:.1f} yrs')),
        ('Base gross yield', lambda k, p: f'<b class="tn">{pc(p["scen"]["base"]["gross_yield"])}</b> <span class="s">{yev[k]}</span>'),
        ('May suit', lambda k, p: suit[k]), ('Main trade-off', lambda k, p: trade[k])]
th = '<tr><th></th>' + ''.join(f'<th><div style="height:6px;background:{COLL[k]};margin-bottom:12px;border-radius:3px"></div>{n}</th>' for k, n, _ in cols) + '</tr>'
tb = ''.join(f'<tr><th>{r}</th>' + ''.join(f'<td>{fn(k, R[k])}</td>' for k, _, _ in cols) + '</tr>' for r, fn in rows)
S_['summary'] = sec('summary', f'''<p class="k rise">Executive summary</p><h2 class="rise d1" style="margin-bottom:22px">Four different commitments, not four versions of the same deal</h2>
<table class="ed rise d2" style="table-layout:fixed"><thead>{th}</thead><tbody>{tb}</tbody></table>''', '',
'Base case only; conservative and optimistic cases are on the financial pages. Fees: Abu Dhabi 2% registration (Naseem), Dubai 4% DLD + admin (SAMANA); Aldar waives the DLD fee on The Wilds.',
'Figures: Expora financial model v4, 13 Dec 2026 · not guaranteed')[1]

# ---------- 3 map (kept; label fix)
S_['map'] = V3['map']

# ---------- 4 growth with status
steps = [('op', 'Operating', 'Sep 2026', 'Etihad Rail, Dubai', 'Passenger station at Al Yalayis, south Dubai. Abu Dhabi–Dubai trains run today.'),
         ('uc', 'Under construction', '2027 → 2032', 'Al Maktoum Airport (DWC)', 'Second runway due by end 2027. Phase 1 target: 150m passengers a year by 2032.'),
         ('ap', 'Approved', 'Sep 2032', 'Metro Gold Line', '42 km, 18 stations, Al Ghubaiba to Jumeirah Golf Estates. Reported via Global Village; stations not yet published.'),
         ('tg', 'Developer target', '2027–2028', 'Palm Jebel Ali', 'First villa handovers expected by Nakheel. Dates can move.')]
st = ''.join(f'''<div class="rise d{i+1}" style="display:flex;flex-direction:column;gap:14px;border-top:2px solid rgba(255,255,255,.4);padding-top:24px">
<span><span class="st {c}">{lab}</span></span><p class="num tn" style="color:#fff;font-size:52px">{y}</p><h3>{t}</h3><p style="font-size:24px">{d}</p></div>''' for i, (c, lab, y, t, d) in enumerate(steps))
S_['growth'] = sec('growth', f'''<div class="bg" style="background-image:url({img('s_sky')});opacity:.16"></div>
<div style="position:relative"><p class="k rise">Dubai 2040 Urban Master Plan · infrastructure status</p>
<h2 class="rise d1" style="max-width:1500px">Growth is moving south. Most of it is still being built.</h2>
<p class="rise d1" style="max-width:1400px">One line is operating today. The rest are approved or under construction, so prices may already include part of the expected benefit.</p></div>
<div style="position:relative;margin-top:auto;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:40px">{st}</div>''', 'sea',
'Status as published by Dubai Media Office, RTA, Etihad Rail and Nakheel, checked 13 Dec 2026. The Gold Line ends at Jumeirah Golf Estates; it does not run to Downtown Jebel Ali.',
'Sources: Dubai Media Office (Apr 2024, Apr 2026); WAM; Gulf News (Sep 2026); The National (Jun 2026) · checked 13 Dec 2026')[1]

# ---------- 5 ownership (revised)
own = [('0%', 'No tax on rent or resale', 'No annual property tax, capital-gains tax or personal income tax on rent. Transfer fees and service charges still apply.'),
       ('AED 2M', 'Golden Visa test', 'Of the units studied, only Naseem and The Wilds pass the AED 2M value test. How off-plan value is counted: confirm with ICP / DLD.'),
       ('Freehold', 'Ownership for all nationalities', 'The three Dubai projects sit in freehold areas. AlJurf is marketed as freehold for all nationalities; confirm title type with ADREC.'),
       ('Escrow', 'Payments protected', 'Off-plan payments go to a regulated escrow account, released as construction progresses.')]
ow = ''.join(f'''<div class="rise d{i+1} rule" style="display:flex;flex-direction:column;gap:14px">
<p class="num" style="color:var(--gold);font-size:58px">{x}</p><h3 style="font-size:30px">{b}</h3><p style="font-size:23px">{c}</p></div>''' for i, (x, b, c) in enumerate(own))
S_['ownership'] = sec('ownership', f'''<p class="k rise">Buying in the UAE</p><h2 class="rise d1">What ownership gives you, and what to confirm</h2>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:40px;margin-top:6px">{ow}</div>
<div class="ph fadein" style="left:96px;top:610px;width:1728px;height:360px;border-radius:14px;background-image:url({img('w_aerial')});background-position:center 60%"></div>''', '',
'Golden Visa: property of AED 2M or more; off-plan from approved developers can qualify, final approval rests with ICP/GDRFA. Escrow: Dubai Law 8 of 2007; Abu Dhabi Law 3 of 2015.',
'Sources: UAE Ministry of Finance; ICP / GDRFA; DLD; ADREC · checked 13 Dec 2026')[1]

# ---------- 6 developers (matrix)
dh = [('imkan', 'IMKAN', 'Naseem AlJurf'), ('aldar', 'Aldar × Dubai Holding', 'The Wilds Residences'), ('samana', 'SAMANA', 'Downtown One · South Haven 2')]
drows = [('Ownership', ['Private; part of Abu Dhabi Capital Group', 'Aldar is listed on ADX; Dubai Holding (Dubai government investment group) brings the land', 'Private Dubai developer; first launch 2018']),
         ('Delivered', ['Makers District, Reem Island (2023); first AlJurf villa phases', 'Large delivered portfolio across Yas, Saadiyat and Al Raha', 'About 6 projects delivered vs about 50 launched (press, 2026)']),
         ('Financials', ['Not published', 'Audited: FY2025 revenue AED 33.8bn, net profit AED 8.8bn, backlog AED 71.7bn', 'Not published']),
         ('Positioning', ['Design-led coastal master community', 'Premium master communities', 'Mid-market, resort amenities, long post-handover plans']),
         ('Execution risk', ['Smaller developer delivering a large plan in phases', 'Low balance-sheet risk; delivery date still a target', 'Many projects at once; long plans rely on buyers keep paying']),
         ('What it means', ['Visit delivered AlJurf phases before booking', 'Lowest counterparty risk here; not a promise of price growth', 'Check DLD project status and escrow progress first'])]
th = '<tr><th></th>' + ''.join(f'<th><div style="height:84px;display:flex;align-items:center"><img src="/_blob/{LOGO[k]}" alt="{n} logo" style="max-height:74px;max-width:230px"></div>{n}<div class="s" style="font-weight:400;margin-top:4px">{p}</div></th>' for k, n, p in dh) + '</tr>'
th = '<thead>' + th + '</thead>'
tb = '<tbody>' + ''.join(f'<tr><th>{r}</th>' + ''.join(f'<td>{x}</td>' for x in v) + '</tr>' for r, v in drows) + '</tbody>'
S_['developers'] = sec('developers', f'''<p class="k rise">Developer intelligence</p><h2 class="rise d1" style="margin-bottom:18px">Three developers, three different risk profiles</h2>
<table class="ed rise d2" style="table-layout:fixed">{th}{tb}</table>''', 'sand',
'Aldar figures from Aldar FY2025 results (Feb 2026). SAMANA delivery count from DXBinteract data as reported in the press; confirm with DLD. IMKAN and SAMANA publish no accounts. Completed-project photographs were not available in the developer documents and are on the missing-data list.',
'Sources: Aldar FY2025 results; IMKAN; DXBinteract via press; DLD · checked 13 Dec 2026')[1]

# ---------- market slides
def market(id, ph, kick, title, price, rent, now, nxt, drivers, risks, verdict, srcs, note):
    def ev(rows):
        return ''.join(f'<li>{tag(t)}{x}</li>' for t, x in rows)
    def lst(rows):
        return ''.join(f'<li>{x}</li>' for x in rows)
    st = ''.join(f'<li><span class="st {c}" style="font-size:13px;padding:5px 8px;margin-right:8px;{"color:#0D4C57;border:1px solid #0D4C57" if c == "ap" else ("background:#E6E6E6;color:#4A4A4A" if c == "tg" else "")}">{l}</span>{x}</li>' for c, l, x in now + nxt)
    return sec(id, f'''<div class="ph fadein" style="left:0;top:0;width:430px;height:1080px;background-image:url({img(ph)})"></div>
<div style="margin-left:380px;margin-top:auto;margin-bottom:auto"><p class="k rise">{kick}</p><h2 class="rise d1" style="font-size:48px;margin-bottom:24px">{title}</h2>
<div style="display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:44px">
<div class="rise d2"><p class="lbl rule">Price evidence</p><ul class="ed-list">{ev(price)}</ul>
<p class="lbl rule" style="margin-top:16px">Rent evidence</p><ul class="ed-list">{ev(rent)}</ul>
<p class="lbl rule" style="margin-top:16px">Infrastructure: today and announced</p><ul class="ed-list">{st}</ul></div>
<div class="rise d3"><p class="lbl rule">Demand drivers</p><ul class="ed-list">{lst(drivers)}</ul>
<p class="lbl rule" style="margin-top:16px">Supply and liquidity risks</p><ul class="ed-list">{lst(risks)}</ul>
<div class="verdict" style="margin-top:20px"><p class="lbl" style="color:var(--gold)">Relative value</p><p style="font:600 25px/1.3 'Plus Jakarta Sans',Arial;color:var(--ink);margin-top:6px">{verdict}</p></div></div></div></div>''',
               '', note, 'Sources: ' + srcs, 'left:476px')[1]

OP, UC, AP, TG = ('st op', 'Operating'), ('uc', 'Building'), ('ap', 'Approved'), ('tg', 'Target')
def s(c, l, x):
    return (c, l, x)
S_['mkt-aljurf'] = market('mkt-aljurf', 'n_beach', 'Naseem AlJurf · Area and market', 'AlJurf: a lifestyle market without price history yet',
    [('ask', f'Naseem unit studied: AED {a(N["psf"])}/sq ft'), ('ask', 'AlJurf median asking ≈ AED 889/sq ft, mostly villas and plots'), ('gap', 'No resale apartment transactions found')],
    [('gap', 'No apartment rental contracts or listings found in AlJurf')],
    [s('op', 'Today', '380 ha master plan, 4.36 km canal, beach and marina'), s('op', 'Today', 'First AlJurf villa phases handed over')],
    [s('uc', 'Building', 'SHA Emirates wellness resort, opening 2028'), s('uc', 'Building', 'Jacob & Co Beachfront Living, target 2028'), s('ap', 'Announced', 'ORA’s BAYN next door, first homes from late 2028')],
    ['Second-home buyers from both Abu Dhabi and Dubai', 'Wellness tourism around SHA Emirates', 'Apartments are a small share of a villa-led community'],
    ['Thin resale and rental market: an exit may take longer', 'Large new supply planned next door (BAYN)', '30+ minutes to the main job centres'],
    'Lifestyle-led. The value case is not yet proven by transactions or rents.',
    'IMKAN website; Property Finder; SHA (Sep 2026); Ohana; ORA · checked 13 Dec 2026',
    'Asking prices are not transactions. The AlJurf median mixes villas and plots, so it is not a like-for-like comparison with a new apartment.')

S_['mkt-wilds'] = market('mkt-wilds', 'w_aerial', 'The Wilds · Area and market', 'Wadi Al Safa 3: a branded premium over Majan',
    [('q', f'The Wilds 3 BR quotation: AED {a(W["psf"])}/sq ft'), ('tx', 'Majan median AED 1,504/sq ft (DLD sales, May 2026): The Wilds is ≈ 6% above'), ('tx', 'Majan: 6,192 sales in 12 months, up 96%')],
    [('rd', 'Majan 3 BR average AED 130,000 a year'), ('ask', 'Majan 3 BR listings AED 130,000–145,000')],
    [s('op', 'Today', 'Sheikh Mohammed bin Zayed Rd, opposite Global Village'), s('op', 'Today', 'Next to Al Barari, Living Legends and Majan')],
    [s('ap', 'Approved', 'Metro Gold Line 2032, close to The Wilds; stations not yet published'), s('uc', 'Building', 'The Acres (Meraas) and other Wadi Al Safa launches')],
    ['Families wanting villa-community amenities at an apartment price', 'Aldar × Dubai Holding brand and master-planned setting', 'Central Park, school and trails planned in'],
    ['Heavy off-plan supply in Majan and Wadi Al Safa to 2030', 'No completed resale inside The Wilds yet', 'Half the price falls due in June 2030, whatever the market'],
    'A premium product priced at a modest premium to Majan, not at a discount.',
    'Aldar offer 9 Nov 2026; Dubai Property Lab (DLD data); Property Finder; RTA · checked 13 Dec 2026',
    'Majan is the nearest district with transaction data; The Wilds units are newer and larger, so the comparison is indicative.')

S_['mkt-jebelali'] = market('mkt-jebelali', 'd_tower', 'Downtown One · Area and market', 'Downtown Jebel Ali: real rents, a new-build premium',
    [('q', f'Unit 1605 quotation: AED {a(D["psf"])}/sq ft after 15% discount'), ('tx', 'Downtown Jebel Ali average ≈ AED 1,326/sq ft, 466 sales: the quote is ≈ 24% above'), ('dev', 'List price before discount: AED 1,931/sq ft')],
    [('rent', 'Suburbia 2 BR, 970–1,026 sq ft: AED 68,250 a year (2026)'), ('rent', 'Suburbia 2 BR, 1,207 sq ft: AED 79,000 a year (2026)')],
    [s('op', 'Today', 'Metro Red Line and Sheikh Zayed Road'), s('op', 'Today', 'JAFZA and Jebel Ali Port job base; Etihad Rail at Al Yalayis')],
    [s('tg', 'Target', 'Palm Jebel Ali first handovers (Nakheel)'), s('ap', 'Approved', 'Gold Line ends at Jumeirah Golf Estates, not in Jebel Ali')],
    ['Workforce of JAFZA, the port and Expo City', 'Metro access on the Red Line', 'Newer stock than the existing towers'],
    ['Quoted 24% above district sales: resale must beat older stock', 'Several new launches nearby compete for buyers and tenants', '35% of the price is still owed after handover'],
    'Rents are evidenced; the price carries a new-build premium.',
    'SAMANA SO-563279; Dubai Property Lab; Property Finder rent transactions; RTA · checked 13 Dec 2026',
    'District average mixes older, completed buildings; a new building usually trades above it.')

S_['mkt-dubaisouth'] = market('mkt-dubaisouth', 's_aerial', 'South Haven 2 · Area and market', 'Dubai South: deep demand, deeper supply',
    [('ask', f'South Haven 2 broker asking ≈ AED {a(H["psf"])}/sq ft (no SAMANA quote)'), ('tx', 'Dubai South average AED 1,656/sq ft, all homes, Jan–Aug 2026'), ('tx', 'Apartment resales average AED 1,401/sq ft (Q3 2026)')],
    [('rd', 'Dubai South average rent AED 82,063 a year, all homes'), ('mk', 'Service charges among Dubai’s lowest, ≈ AED 6–14/sq ft')],
    [s('op', 'Today', 'Al Maktoum Airport (DWC) operating'), s('op', 'Today', 'Emaar South and South Bay handing over homes')],
    [s('uc', 'Building', 'Second DWC runway by end 2027'), s('uc', 'Building', 'DWC phase 1: 150m passengers a year by 2032')],
    ['Airport and logistics jobs as DWC expands', '12,428 home sales in eight months of 2026', 'Lowest entry price of the four'],
    ['Largest off-plan pipeline of the four areas', 'Many similar SAMANA and other launches at resale', 'Completion date and plan not confirmed by SAMANA'],
    'Below area averages if a SAMANA quote confirms it. Highest supply risk.',
    'Anarock via Khaleej Times; Metropolitan Q3 2026; Dubai Media Office; Gulf News · checked 13 Dec 2026',
    'The South Haven 2 price is a broker asking price. Re-test value once SAMANA quotes a unit.')

# ---------- naseem-dev (wording fixed) and wilds-dev (claims softened)
nd = V3['naseem-dev']
for o, n_ in [('A beach-access community', 'Beach access inside the community'), ('Crystal-clear sea water, rare anywhere on the UAE coast.', 'Private beach and marina within AlJurf, per the IMKAN brochure.'),
              ('The only apartments among villas', 'Apartments in a villa-led community'), ('Everything around is villas: scarce supply, premium address.', 'Most homes around are villas, so apartment supply is limited.'),
              ('The first SHA in the UAE and the Middle East: SHA Longevity and the famous SHA clinic.', 'SHA’s first wellness resort in the Middle East; opening announced for 2028.'),
              ('Sea views and villa views', 'Sea or community views'), ('Apartments look over the sea or the community, the views people want to live with.', 'Depends on the unit: confirm the view on the floor plan before booking.'),
              ('Naseem is the only apartment project in its villa community. SHA Emirates is the first SHA wellness resort in the UAE and the Middle East.', 'AlJurf is villa-led with a few apartment projects. SHA Emirates opening was moved to 2028 (SHA statement, Sep 2026).')]:
    assert o in nd, o
    nd = nd.replace(o, n_)
S_['naseem-dev'] = nd
wd = V3['wilds-dev']
for o, n_ in [('Why The Wilds gains value', 'What supports The Wilds, and what does not'), ('Why this partnership drives capital growth', 'What the partnership brings'),
              ('Brand premium at resale', 'Brand at resale'), ('Buyers pay more for trusted names.', 'Can support demand; it does not guarantee growth.'),
              ('Why owning one holds its value', 'Why the setting matters'), ('Value follows the villas', 'A villa-led setting'), ('A premium address lifts apartments too.', 'Apartments are a minority of the community.'),
              ('Proven delivery', 'Delivery record')]:
    assert o in wd, o
    wd = wd.replace(o, n_)
S_['wilds-dev'] = wd

# ---------- heroes (facts updated)
S_['naseem-a'] = hero('naseem-a', 'n_canal', 'Project 1 · IMKAN · AlJurf, Abu Dhabi', 'Naseem AlJurf',
      [('Handover', 'Q2–Q3 2028'), ('Unit studied', f'3 BR · {a(N["sqft"])} sq ft'), ('Price', f'AED {m(N["price"])} · {a(N["psf"])}/sq ft'), ('Payment plan', '40 / 60'), ('Price basis', 'Listing, not a quote')],
      'Beachfront community inside AlJurf. Plan 40:60 from the IMKAN website. Price from a Bayut listing (Dec 2026); an IMKAN quotation is needed.')[1]
S_['wilds-a'] = hero('wilds-a', 'w_stream', 'Project 2 · Aldar × Dubai Holding · Wadi Al Safa 3', 'The Wilds Residences',
      [('Handover', 'June 2030'), ('Unit quoted', f'3 BR + maid · {a(W["sqft"])} sq ft'), ('Price', f'AED {m(W["price"])} · {a(W["psf"])}/sq ft'), ('Payment plan', '50 / 50'), ('Offer', '4% DLD waived · 2% back at keys')],
      'Aldar promotion sheet dated 9 Nov 2026: DLD fee waived, 2% rebate on handover, 1-year AMC and DLP waivers; valid while units last, non-binding until SPA.')[1]
S_['dt1-a'] = hero('dt1-a', 'd_hero', 'Project 3 · SAMANA · Downtown Jebel Ali', 'SAMANA Downtown One',
      [('Handover', 'Dec 2029 (anticipated)'), ('Unit quoted', f'1605 · 2 BR · {a(D["sqft"])} sq ft'), ('Price', f'AED {m(D["price"])} · {a(D["psf"])}/sq ft'), ('Payment plan', '10% + 1% a month × 70')],
      'SAMANA quotation SO-563279 dated 11 Dec 2026, valid one day: AED 1,822,353 less 15%. The factbook shows 80-month plans; the quotation uses 70 months plus four 5% payments.', portrait=True, pos='center 30%')[1]
S_['sh2-a'] = hero('sh2-a', 's_day', 'Project 4 · SAMANA · Dubai South', 'SAMANA South Haven 2',
      [('Handover', 'To be confirmed'), ('Unit studied', f'2 BR + store · {a(H["sqft"])} sq ft'), ('Price', f'≈ AED {m(H["price"])} · {a(H["psf"])}/sq ft'), ('Payment plan', 'To be confirmed'), ('Price basis', 'Broker asking, illustrative')],
      'No SAMANA quotation or official completion date yet. The brochure’s “8%+ returns” is a marketing claim and is not used.')[1]
for k in ['naseem-g', 'wilds-g', 'dt1-g', 'sh2-g']:
    S_[k] = V3[k]

# ---------- promotion slide
pp = PR
prow = [('Price, same unit', a(pp['price']), a(pp['price']), '—'),
        ('DLD fee 4%, at booking', a(pp['standard']['dld']), '0', a(pp['saving_confirmed'])),
        ('Admin fee (assumed)', a(pp['standard']['admin']), a(pp['promo']['admin']), '—'),
        ('Cash at booking, incl. fees', a(pp['standard']['cash_today']), a(pp['promo']['cash_today']), a(pp['standard']['cash_today'] - pp['promo']['cash_today'])),
        ('Rebate at handover, Jun 2030', '0', '−' + a(pp['saving_conditional']), a(pp['saving_conditional'])),
        ('Total cost', a(pp['standard']['total_cost']), a(pp['promo']['total_cost']), a(pp['saving_total']))]
pt = ''.join(f'<tr{" class=hl" if i == 5 else ""}><td style="width:380px">{r}</td><td>{x}</td><td>{y}</td><td style="color:#86C9A6">{z}</td></tr>' for i, (r, x, y, z) in enumerate(prow))
S_['wilds-promo'] = sec('wilds-promo', f'''<p class="k rise">The Wilds · Aldar promotion, tested on the quoted 3 BR</p>
<h2 class="rise d1" style="margin-bottom:26px">AED {a(pp['saving_total'])} lower total cost; AED {a(pp['saving_confirmed'])} of it is certain at booking</h2>
<div style="display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:64px">
<div class="rise d2"><table class="ft"><tr><th>AED</th><th>Standard terms</th><th>With promotion</th><th>Difference</th></tr>{pt}</table>
<p style="font-size:21px;margin-top:20px">Same plan either way: 10% at booking, 40% in instalments to Sep 2029, 50% at handover in June 2030. Saving = {pc(pp['saving_pct'])} of price.</p>
<div style="display:grid;grid-template-columns:1fr 1.3fr 1fr;margin-top:30px;border-top:3px solid #86C9A6">
<div style="padding-top:14px"><p class="lbl" style="color:#86C9A6">Jan 2027 · booking</p><p style="font-size:21px;margin-top:4px">Pay AED {a(pp['promo']['cash_today'])}; DLD saving realised</p></div>
<div style="padding-top:14px;border-left:1px solid rgba(255,255,255,.2);padding-left:18px"><p class="lbl" style="color:rgba(255,255,255,.7)">Dec 2027 – Sep 2029</p><p style="font-size:21px;margin-top:4px">40% in instalments; no promotion effect</p></div>
<div style="padding-top:14px;border-left:1px solid rgba(255,255,255,.2);padding-left:18px"><p class="lbl" style="color:#E2B964">Jun 2030 · handover</p><p style="font-size:21px;margin-top:4px">Pay 50%; 2% rebate due back</p></div></div></div>
<div class="rise d3" style="display:flex;flex-direction:column;gap:22px">
<div style="border-left:6px solid #86C9A6;padding-left:22px"><p class="lbl" style="color:#86C9A6">Confirmed in the offer</p><p style="font-size:23px;margin-top:6px">4% DLD fee waived: <b style="color:#fff">AED {a(pp['saving_confirmed'])}</b> less cash at booking.</p></div>
<div style="border-left:6px solid #E2B964;padding-left:22px"><p class="lbl" style="color:#E2B964">Conditional</p><p style="font-size:23px;margin-top:6px">2% rebate, <b style="color:#fff">AED {a(pp['saving_conditional'])}</b>, paid on handover in 2030, once the plan is paid. 1-year AMC and DLP waivers: value not stated (one year of service charge is ≈ AED {a(pp['amc_waiver_est'])} at an assumed rate) and not counted above.</p></div>
<div style="border-left:6px solid rgba(255,255,255,.4);padding-left:22px"><p class="lbl" style="color:rgba(255,255,255,.7)">Eligibility and expiry</p><p style="font-size:23px;margin-top:6px">Aldar sheet dated 9 Nov 2026: “valid while units last”, non-binding until the SPA is signed. Confirm it is still live and written into the SPA.</p></div>
</div></div>''', 'fin', 'There is no service-charge waiver for The Wilds on the Aldar sheet; the 5-year waiver applies to another Aldar project. Earlier versions said “2% discount”: the sheet says “2% rebate on handover”.',
'Source: Aldar Live Promotions sheet, 9 Nov 2026 · Expora model v4')[1]

# ---------- unit slides
def ptimeline(p, light=True):
    """SVG: each payment as a bar (sqrt height) on a 2027–2034 axis, with cumulative line."""
    w, h, x0, x1 = 900, 230, 40, 880
    t0, t1 = dt.date(2027, 1, 1), dt.date(2034, 1, 1)
    X = lambda d: x0 + (x1 - x0) * (dt.date.fromisoformat(d) - t0).days / (t1 - t0).days
    mx = max(v for _, _, v in p['schedule'])
    bars, cum, pts, tot = '', 0, [], p['price']
    col = COLL[p['key']]
    for d, _, v in p['schedule']:
        bh = 150 * (v / mx) ** .5
        bars += f'<rect x="{X(d)-3:.1f}" y="{190-bh:.1f}" width="6" height="{bh:.1f}" fill="{col}"/>'
        cum += v
        pts.append(f'{X(d):.1f},{190-150*cum/tot:.1f}')
    hx = X(p['handover'])
    ax = ''.join(f'<line x1="{X(f"{y}-01-01"):.1f}" y1="190" x2="{X(f"{y}-01-01"):.1f}" y2="196" stroke="#6E7C7E"/><text x="{X(f"{y}-01-01")+4:.1f}" y="216" font-size="17" fill="#6E7C7E">{y}</text>' for y in range(2027, 2034))
    return f'''<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Dated payment schedule">
<style>text{{font-family:Inter,Arial,sans-serif}}</style><line x1="{x0}" y1="190" x2="{x1}" y2="190" stroke="#6E7C7E"/>{ax}
<line x1="{hx:.1f}" y1="20" x2="{hx:.1f}" y2="190" stroke="#142629" stroke-dasharray="4 4"/><text x="{hx+6:.1f}" y="30" font-size="17" font-weight="700" fill="#142629">Handover</text>
{bars}<polyline points="{' '.join(pts)}" fill="none" stroke="#142629" stroke-width="2"/><rect x="{x1-330}" y="8" width="10" height="16" fill="{col}"/><text x="{x1-314}" y="21" font-size="16" fill="#3F5053">each payment</text><line x1="{x1-190}" y1="16" x2="{x1-160}" y2="16" stroke="#142629" stroke-width="2"/><text x="{x1-152}" y="21" font-size="16" fill="#3F5053">share paid, to 100%</text></svg>'''

def unit(id, p, plan, plancap, badge, rows, sched_lines, note, srcs):
    rs = ''.join(f'<tr><th>{x}</th><td>{y}</td></tr>' for x, y in rows)
    sl = ''.join(f'<li>{x}</li>' for x in sched_lines)
    return sec(id, f'''<p class="k rise">{p['name']} · Unit profile</p>
<div style="display:flex;align-items:center;gap:22px;margin-bottom:22px" class="rise d1"><h2 style="margin:0;font-size:50px">{p['unit'].split(' (')[0]}</h2>{badge}</div>
<div style="display:grid;grid-template-columns:900px minmax(0,1fr);gap:56px">
<div class="rise d2"><div style="height:450px;background:#fff url({img(plan)}) center/contain no-repeat;border:1px solid var(--line);border-radius:10px"></div>
<p class="s" style="margin-top:8px">{plancap}</p><div style="margin-top:6px">{ptimeline(p)}</div></div>
<div class="rise d3"><table class="ed"><tbody>{rs}</tbody></table>
<p class="lbl rule" style="margin-top:18px">Dated payment schedule</p><ul class="ed-list">{sl}</ul></div></div>''', '', note, 'Sources: ' + srcs)[1]

def sline(p):
    return p
S_['unit-naseem'] = unit('unit-naseem', N, 'plan_naseem', 'Official IMKAN plan, 3 BR West Block types 1–4 (levels G–3). Exact type, floor and view not yet selected.',
    '<span class="ill">Illustrative · listing price</span>',
    [('Unit no. · floor', 'Not selected · G–3'), ('Orientation · view', 'To confirm'), ('Area', f'{a(N["sqft"])} sq ft (brochure range 1,959–2,637)'), ('Total price', f'AED {a(N["price"])}'),
     ('Per sq ft', f'AED {a(N["psf"])}'), ('Registration 2%', f'AED {a(N["fees"])} (payer to confirm)'), ('Paid at booking', f'AED {a(N["cash_today"])} incl. fees'),
     ('Due at handover', f'AED {a(N["at_handover"])} (60%)'), ('After handover', 'Nothing; service charge only')],
    ['<b>Jan 2027</b> · 10% + 2% registration', '<b>Apr 2027 – Jul 2028</b> · six payments of 5% (dates assumed)', '<b>Aug 2028</b> · 60% at handover'],
    'Unit type from the IMKAN brochure; price from a Bayut listing (Dec 2026). Request an IMKAN quotation with unit number, floor and view.', 'IMKAN brochure p115–117; IMKAN website 40:60 plan; Bayut')
S_['unit-wilds'] = unit('unit-wilds', W, 'plan_wilds', 'Official Aldar plan, 3 BR with maid’s room (brochure). Unit number, floor and view not shown on the offer sheet.',
    '<span class="qt">Aldar quotation · 9 Nov 2026</span>',
    [('Unit no. · floor', 'Quoted by Aldar; number not on sheet'), ('Orientation · view', 'To confirm'), ('Area', f'186.61 m² = {a(W["sqft"])} sq ft'), ('Total price', f'AED {a(W["price"])}'),
     ('Per sq ft', f'AED {a(W["psf"])}'), ('DLD 4%', 'Waived by promotion (admin AED 4,200 assumed)'), ('Paid at booking', f'AED {a(W["cash_today"])} incl. fees'),
     ('Due at handover', f'AED {a(W["at_handover"])} (50%), less 2% rebate'), ('After handover', 'Nothing; service charge only')],
    ['<b>Jan 2027</b> · 10% booking (AED 318,980)', '<b>Dec 2027 – Sep 2029</b> · eight payments of 5% (dates assumed)', '<b>Jun 2030</b> · 50% at handover; 2% rebate due'],
    'Price and plan from the Aldar promotions sheet (9 Nov 2026), subject to availability and non-binding until SPA.', 'Aldar promotions sheet 9 Nov 2026; Aldar brochure p30')
S_['unit-dt1'] = unit('unit-dt1', D, 'plan_dt1', 'Official SAMANA plan for unit 1605; keyplan covers units 1505–1905 on typical floors 15–19.',
    '<span class="qt">SAMANA quotation · 11 Dec 2026</span>',
    [('Unit no. · floor', '1605 · 16th floor'), ('Orientation · view', 'To confirm from keyplan'), ('Area', f'{D["sqft"]:,.2f} sq ft · 1 parking'), ('Total price', f'AED {a(D["price"])} (15% off {a(1822352.95)})'),
     ('Per sq ft', f'AED {a(D["psf"])}'), ('DLD 4% + admin', f'AED {a(D["fees"])}'), ('Paid at booking', f'AED {a(D["cash_today"])} incl. fees'),
     ('Due at handover', f'AED {a(D["at_handover"])} (a normal 1% month)'), ('After handover', f'AED {a(D["after_handover"])} to Nov 2032')],
    ['<b>Jan 2027</b> · 10% (AED 154,900) + DLD and admin', '<b>Feb 2027 – Nov 2032</b> · 1% a month × 70 (AED 15,490)', '<b>Jul 2027, Jan 2028, Jul 2028, Jan 2029</b> · 5% each (AED 77,450)'],
    'Quotation SO-563279 was valid for one day; a fresh quotation is needed before booking. Factbook plans (80 months) differ from this quotation (70 months).', 'SAMANA sales offer SO-563279; SAMANA factbook')
S_['unit-sh2'] = unit('unit-sh2', H, 'plan_sh2', 'Official SAMANA plan, 2 Bedroom + Store, units 204–604 (floors 2–6). Unit and price not quoted by SAMANA.',
    '<span class="ill">Illustrative · not quoted</span>',
    [('Unit no. · floor', 'Not selected · floors 2–6'), ('Orientation · view', 'To confirm'), ('Area', f'{a(H["sqft"])} sq ft (assumed)'), ('Total price', f'≈ AED {a(H["price"])} (broker asking)'),
     ('Per sq ft', f'≈ AED {a(H["psf"])}'), ('DLD 4% + admin', f'AED {a(H["fees"])}'), ('Paid at booking', f'AED {a(H["cash_today"])} incl. fees'),
     ('Due at handover', 'Assumed a normal 1% month'), ('After handover', f'≈ AED {a(H["after_handover"])} to Sep 2033 (assumed)')],
    ['<b>Jan 2027</b> · 10% + DLD and admin (assumed)', '<b>Jul 2027, Jan 2028</b> · 5% each (assumed)', '<b>Feb 2027 – Sep 2033</b> · 1% a month × 80 (assumed)'],
    'All terms illustrative until SAMANA issues a quotation with unit number, completion date and payment plan.', 'SAMANA South Haven 2 brochure p28; broker listings Oct 2026')

# ---------- financial pages
FN = [('naseem', 'Naseem AlJurf'), ('wilds', 'The Wilds'), ('dt1', 'Downtown One'), ('sh2', 'South Haven 2')]

# F1 capital required
mxt = max(R[k]['before_handover'] + R[k]['at_handover'] + R[k]['after_handover'] for k in KEYS)
def seg(w, c, t, dark=False):
    return f'<div style="width:{w:.2f}%;background:{c};color:{"#0E1F22" if not dark else "#fff"};display:flex;align-items:center;padding:0 10px;font:600 19px/1 Inter,Arial;white-space:nowrap;overflow:hidden">{t}</div>'
fr = ''
for k, n in FN:
    p = R[k]
    parts = [(p['cash_today'], '#E9F0F0', 'Today'), (p['before_handover'] - p['cash_today'], COL[k], 'Before keys'), (p['at_handover'], '#5E7B80', 'At keys'), (p['after_handover'], '#2E4549', 'After keys')]
    tot = sum(x for x, _, _ in parts)
    bars = ''.join(seg(100 * x / mxt, c, m(x) if 100 * x / mxt > 4.5 else '', dark=(c in ('#5E7B80', '#2E4549'))) for x, c, _ in parts if x > 0)
    fr += f'''<div style="display:grid;grid-template-columns:300px minmax(0,1fr) 200px;gap:28px;align-items:center">
<div><h3 style="font-size:28px">{n}</h3><p style="font-size:19px;color:rgba(255,255,255,.6)">{basis[k].split("</span>")[1]} · handover {mon(p["handover"])}</p></div>
<div style="display:flex;height:58px;border-radius:6px;overflow:hidden;gap:2px">{bars}</div><p class="tn" style="font:700 28px/1 'Plus Jakarta Sans',Arial;color:#fff;text-align:right">AED {m(tot)}</p></div>'''
leg = ''.join(f'<span style="display:inline-flex;align-items:center;gap:10px;font-size:20px;color:#D6E2E3;margin-right:28px"><span style="width:22px;height:22px;border-radius:4px;background:{c}"></span>{t}</span>' for c, t in [('#E9F0F0', 'Paid today, incl. fees'), ('linear-gradient(90deg,#E2B964,#86C9A6,#72B4E3,#E8917A)', 'Rest of construction'), ('#5E7B80', 'At handover'), ('#2E4549', 'After handover')])
cap_tbl = ''.join(f'<tr><td>{n}</td><td>{a(R[k]["cash_today"])}</td><td>{a(R[k]["first12"])}</td><td>{a(R[k]["before_handover"])}</td><td>{a(R[k]["at_handover"])}</td><td>{a(R[k]["after_handover"]) if R[k]["after_handover"] else "—"}</td><td>{a(R[k]["fees"])}</td></tr>' for k, n in FN)
S_['fin-capital'] = sec('fin-capital', f'''<p class="k rise">Financial intelligence · 1 of 5</p><h2 class="rise d1" style="margin-bottom:28px">How much cash you need, and when</h2>
<div class="rise d2" style="display:flex;flex-direction:column;gap:26px">{fr}</div>
<div class="rise d2" style="margin-top:22px">{leg}</div>
<table class="ft rise d3" style="margin-top:24px"><tr><th>AED</th><th>Today</th><th>First 12 months</th><th>Before handover</th><th>At handover</th><th>After handover</th><th>Fees in the above</th></tr>{cap_tbl}</table>''', 'fin',
'All amounts include government fees. Today = booking on 15 Jan 2027. First 12 months and before handover are cumulative. The Wilds 2% rebate (AED 63,796) is paid back at handover and is not netted here.',
'Expora financial model v4 · booking assumed 15 Jan 2027')[1]

# F2 cumulative cash line chart
def cumser(p):
    ev = [(p['schedule'][0][0], p['fees'])] + [(d, v) for d, _, v in p['schedule']]
    if p['rebate']:
        ev.append((p['handover'], -p['rebate']))
    ev.sort(key=lambda x: (x[0], -x[1]))
    c, out = 0, []
    for d, v in ev:
        c += v
        out.append((d, c))
    return out
cw, chh, L, T, Rr, B = 1728, 600, 110, 20, 1480, 540
t0, t1 = dt.date(2027, 1, 1), dt.date(2034, 1, 1)
XX = lambda d: L + (Rr - L) * (dt.date.fromisoformat(d) - t0).days / (t1 - t0).days
YY = lambda v: B - (B - T) * v / 3.4e6
grid = ''.join(f'<line x1="{L}" y1="{YY(v):.0f}" x2="{Rr}" y2="{YY(v):.0f}" stroke="rgba(255,255,255,.12)"/><text x="{L-14}" y="{YY(v)+6:.0f}" font-size="19" fill="rgba(255,255,255,.6)" text-anchor="end">{v/1e6:.1f}M</text>' for v in [0, 0.5e6, 1e6, 1.5e6, 2e6, 2.5e6, 3e6])
grid += ''.join(f'<text x="{XX(f"{y}-07-01"):.0f}" y="{B+34}" font-size="19" fill="rgba(255,255,255,.6)" text-anchor="middle">{y}</text><line x1="{XX(f"{y}-01-01"):.0f}" y1="{B}" x2="{XX(f"{y}-01-01"):.0f}" y2="{B+8}" stroke="rgba(255,255,255,.4)"/>' for y in range(2027, 2034))
lines, labs = '', []
for k, n in FN:
    ser = cumser(R[k])
    pts = []
    prev = YY(0)
    for d, v in ser:
        x = XX(d)
        pts.append(f'{x:.1f},{prev:.1f}')
        pts.append(f'{x:.1f},{YY(v):.1f}')
        prev = YY(v)
    pts.append(f'{Rr:.1f},{prev:.1f}')
    lines += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{COL[k]}" stroke-width="4" stroke-linejoin="round"/>'
    hx = XX(R[k]['handover'])
    lines += f'<circle cx="{hx:.1f}" cy="{YY(R[k]["before_handover"] + R[k]["at_handover"] + (0 if not R[k]["rebate"] else 0)):.1f}" r="0"/>'
    labs.append((prev, k, n, ser[-1][1]))
# end labels, spread to avoid overlap
labs.sort()
ys = []
for y, k, n, v in labs:
    y = max(y, (ys[-1] + 52) if ys else y)
    ys.append(y)
    lines += f'<text x="{Rr+18}" y="{y+7:.0f}" font-size="22" font-weight="700" fill="{COL[k]}">{n}</text><text x="{Rr+18}" y="{y+31:.0f}" font-size="19" fill="rgba(255,255,255,.75)">AED {m(v)}</text>'
hmarks = ''.join(f'<g><line x1="{XX(R[k]["handover"]):.1f}" y1="{T}" x2="{XX(R[k]["handover"]):.1f}" y2="{B}" stroke="{COL[k]}" stroke-dasharray="3 6" stroke-width="2" opacity=".7"/></g>' for k in KEYS)
svg2 = f'<svg viewBox="0 0 {cw} {chh}" width="{cw}" height="{chh}" role="img" aria-label="Cumulative cash paid by each project, 2027 to 2033"><style>text{{font-family:Inter,Arial,sans-serif;font-variant-numeric:tabular-nums}}</style>{grid}{hmarks}{lines}</svg>'
S_['fin-timeline'] = sec('fin-timeline', f'''<p class="k rise">Financial intelligence · 2 of 5</p><h2 class="rise d1" style="margin-bottom:14px">Cumulative cash paid, 2027–2033</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:18px">Dashed lines mark each handover. Naseem and The Wilds step up sharply at keys; the SAMANA lines keep rising for years after keys.</p>
<div class="rise d2">{svg2}</div>''', 'fin',
'Includes fees at booking. The Wilds line drops by the 2% rebate at handover (conditional). Instalment dates for Naseem and The Wilds are assumed from the published percentages; SAMANA South Haven 2 is illustrative.',
'Expora financial model v4 · dated schedules in appendix A2')[1]

# F3 rent and yield
yr = ''
ev_lbl = {'naseem': 'Assumption only', 'wilds': 'Majan 3 BR data', 'dt1': '2026 rent contracts', 'sh2': 'Area average'}
for k, n in FN:
    p = R[k]; sc = p['scen']
    yr += f'''<tr><td>{n}<div style="font-size:17px;color:rgba(255,255,255,.55)">{ev_lbl[k]}</div></td><td>{a(sc['cons']['rent'])} / <b>{a(sc['base']['rent'])}</b> / {a(sc['opt']['rent'])}</td>
<td>{a(p['service_charge'])}</td><td>{a(sc['base']['rent'] * .15)}</td><td>{pc(sc['cons']['gross_yield'])} / <b>{pc(sc['base']['gross_yield'])}</b> / {pc(sc['opt']['gross_yield'])}</td><td><b>{pc(sc['base']['net_yield'])}</b></td></tr>'''
S_['fin-yield'] = sec('fin-yield', f'''<p class="k rise">Financial intelligence · 3 of 5</p><h2 class="rise d1" style="margin-bottom:12px">Rent and yield: net is much lower than gross</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:26px;max-width:1500px">After service charges and running costs, base net yields are 2.3–3.3% on price. Naseem’s rent has no market evidence yet, so its yield is the least reliable.</p>
<table class="ft rise d2"><tr><th>Project · rent evidence</th><th>Annual rent AED · cons / base / opt</th><th>Service charge</th><th>Other costs 15%</th><th>Gross yield</th><th>Net yield, base</th></tr>{yr}</table>
<div class="rise d3" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:48px;margin-top:34px">
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">Vacancy</p><p style="font-size:21px;margin-top:4px">3 months to find the first tenant after handover; then fully let.</p></div>
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">Service charges</p><p style="font-size:21px;margin-top:4px">Assumed AED 12–18/sq ft a year; no project has published a rate yet.</p></div>
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">Other costs</p><p style="font-size:21px;margin-top:4px">15% of rent for management, maintenance and letting.</p></div></div>''', 'fin',
'Yields on purchase price. Net yield = (rent − service charge − 15% other costs) ÷ price. Rent grows 2% a year in the model. Not a forecast of actual rent.',
'Rent evidence: Property Finder, Anarock, Dubai Property Lab · Expora model v4')[1]

# F4 SAMANA coverage
def covbar(k, n):
    p = R[k]; b = p['scen']['base']
    inst, rent = b['inst_yr1'], b['net_rent']
    w = 1100
    rw = w * rent / inst
    return f'''<div style="display:grid;grid-template-columns:300px {w}px minmax(0,1fr);gap:28px;align-items:center;height:80px">
<div><h3 style="font-size:28px">{n}</h3><p style="font-size:19px;color:rgba(255,255,255,.6)">Instalments AED {a(inst)} a year</p></div>
<div style="display:flex;height:64px;border-radius:6px;overflow:hidden"><div style="width:{rw:.0f}px;background:{COL[k]};color:#0E1F22;display:flex;align-items:center;padding:0 12px;font:700 21px/1 Inter,Arial;white-space:nowrap">Net rent {a(rent)}</div>
<div style="flex:1;background:repeating-linear-gradient(135deg,#2E4549 0 10px,#273B3F 10px 20px);display:flex;align-items:center;padding:0 16px;font:700 21px/1 Inter,Arial;color:#fff">You fund AED {a(b['shortfall_yr1'])}</div></div>
<p class="tn" style="font:700 40px/1 'Plus Jakarta Sans',Arial;color:#fff">{pc(b['cover'], 0)}<span style="font-size:20px;font-weight:500;color:rgba(255,255,255,.6)"> covered</span></p></div>'''
ct = ''.join(f'<tr><td>{n}</td><td>{pc(R[k]["scen"]["cons"]["cover"],0)} / <b>{pc(R[k]["scen"]["base"]["cover"],0)}</b> / {pc(R[k]["scen"]["opt"]["cover"],0)}</td><td>{a(R[k]["scen"]["cons"]["shortfall_yr1"])} / <b>{a(R[k]["scen"]["base"]["shortfall_yr1"])}</b> / {a(R[k]["scen"]["opt"]["shortfall_yr1"])}</td><td>{a(R[k]["after_handover"])} over {R[k]["after_handover_years"]:.1f} yrs</td><td>{mon(R[k]["last_payment"])}</td></tr>' for k, n in FN[2:])
S_['fin-coverage'] = sec('fin-coverage', f'''<p class="k rise">Financial intelligence · 4 of 5</p><h2 class="rise d1" style="margin-bottom:12px">The rent does not pay the SAMANA instalments</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:36px;max-width:1500px">In the first full year after handover, base net rent covers only about a quarter of the 1% monthly instalments. The rest comes from your own pocket.</p>
<div class="rise d2" style="display:flex;flex-direction:column;gap:30px">{covbar('dt1', 'Downtown One')}{covbar('sh2', 'South Haven 2')}</div>
<div class="rise d3" style="display:grid;grid-template-columns:1fr 1fr;gap:48px;margin-top:40px">
<div style="border-left:5px solid {COL['dt1']};padding-left:22px"><p class="lbl" style="color:{COL['dt1']}">Downtown One · budget from other income</p><p style="font:700 44px/1.1 'Plus Jakarta Sans',Arial;color:#fff;margin-top:6px" class="tn">≈ AED {a(D['scen']['base']['shortfall_yr1']/12)} a month</p><p style="font-size:21px;margin-top:4px">base case, until the last instalment in {mon(D['last_payment'])}</p></div>
<div style="border-left:5px solid {COL['sh2']};padding-left:22px"><p class="lbl" style="color:{COL['sh2']}">South Haven 2 · budget from other income</p><p style="font:700 44px/1.1 'Plus Jakarta Sans',Arial;color:#fff;margin-top:6px" class="tn">≈ AED {a(H['scen']['base']['shortfall_yr1']/12)} a month</p><p style="font-size:21px;margin-top:4px">base case, until the last instalment in {mon(H['last_payment'])} (assumed plan)</p></div></div>
<table class="ft rise d3" style="margin-top:36px"><tr><th>Project</th><th>Rent coverage · cons / base / opt</th><th>You fund, AED a year · cons / base / opt</th><th>Owed after handover</th><th>Last instalment</th></tr>{ct}</table>''', 'fin',
'Coverage = net rent received in months 4–15 after handover ÷ instalments due in the same months. Net rent after service charge and 15% other costs. South Haven 2 plan assumed.',
'Expora model v4 · SAMANA SO-563279; South Haven 2 assumed 80-month plan')[1]

# F5 returns
rr = ''
for k, n in FN:
    p = R[k]; sc = p['scen']
    rr += f'''<tr><td>{n}</td><td>AED {m(p['breakeven_value'])} <span style="color:rgba(255,255,255,.55)">(+{pc(p['breakeven_pct'])})</span></td>
<td>{pc(sc['cons']['exitA']['irr'])} / <b>{pc(sc['base']['exitA']['irr'])}</b> / {pc(sc['opt']['exitA']['irr'])}</td>
<td>{pc(sc['cons']['exitB']['irr'])} / <b>{pc(sc['base']['exitB']['irr'])}</b> / {pc(sc['opt']['exitB']['irr'])}</td>
<td><b>{pc(sc['base']['exitB']['roic'], 0)}</b></td><td>{a(sc['base']['exitB']['profit'])}</td></tr>'''
S_['fin-returns'] = sec('fin-returns', f'''<p class="k rise">Financial intelligence · 5 of 5</p><h2 class="rise d1" style="margin-bottom:12px">Returns under three scenarios, none guaranteed</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:26px;max-width:1550px">Values grow 0% / 3% / 6% a year from today’s price. With no growth, every project loses money if sold at handover, and holding for five years earns under 2% a year.</p>
<table class="ft rise d2" style="table-layout:fixed"><colgroup><col style="width:250px"><col style="width:330px"><col><col><col style="width:200px"><col style="width:200px"></colgroup><tr><th>Project</th><th>Break-even sale price at handover</th><th>Sell at handover · IRR</th><th>Rent 5 yrs, then sell · IRR</th><th>Return on cash, base</th><th>Profit, base AED</th></tr>{rr}</table>
<div class="rise d3" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:48px;margin-top:34px">
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">Exit A · sell at handover</p><p style="font-size:21px;margin-top:4px">Buyer pays any balance still owed. Selling earlier, by assignment, depends on developer rules and fees: to confirm.</p></div>
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">Exit B · rent, then sell</p><p style="font-size:21px;margin-top:4px">Let from 3 months after handover, sell after 5 years. Selling costs 2% + AED 5,000.</p></div>
<div style="border-left:5px solid #E2B964;padding-left:20px"><p class="lbl" style="color:#E2B964">How to read IRR</p><p style="font-size:21px;margin-top:4px">Annual return on dated cash flows. A higher IRR on a small cheque is not more money: compare profit too.</p></div></div>''', 'fin',
'IRR from dated monthly cash flows (XIRR). Return on invested cash = profit ÷ total cash put in. Break-even = sale price that returns all cash paid after 2% + AED 5,000 selling costs, at handover. Scenarios are illustrations, not forecasts.',
'Expora model v4 · scenarios: cons 0% / base 3% / opt 6% a year')[1]

# ---------- recommendation matrix
rec = [('Objective', ['An early, finished coastal home; pay in full by 2028', 'Capital growth with a blue-chip counterparty', 'Long monthly plan running past keys', 'Lowest entry ticket']),
       ('Evidence', ['Developer documents and a listing; no rent or resale data', 'Aldar quotation; Majan sales and rents', 'Unit quotation; district sales and 2026 rent contracts', 'Area sales and rents; no SAMANA quotation']),
       ('Commitment', [f'AED {m(N["before_handover"])} before keys, {m(N["at_handover"])} at keys', f'AED {m(W["before_handover"])} before keys, {m(W["at_handover"])} at keys', f'AED {m(D["before_handover"])} before keys, {m(D["after_handover"])} after', f'≈ AED {m(H["before_handover"])} before keys, {m(H["after_handover"])} after']),
       ('Trade-off', ['Least evidence on rent and exit', 'Largest single payment, in 2030', 'Price 24% above district sales', 'Highest new supply; terms unconfirmed']),
       ('Thesis fails if', ['AlJurf rents stay thin after handover', 'Majan supply pushes resale below the quote', 'Rents stall while instalments run to 2032', 'SAMANA quotes above ≈ AED 1,400/sq ft or delays']),
       ('Verify first', ['IMKAN quote, fee payer, title type, rents', 'Promo still live; unit no.; AMC / DLP terms', 'New quotation; view; assignment rules', 'Quote, completion date and plan'])]
th = '<tr><th></th>' + ''.join(f'<th><div style="height:6px;background:{COLL[k]};margin-bottom:12px;border-radius:3px"></div>{n}</th>' for k, n in FN) + '</tr>'
th = '<thead>' + th + '</thead>'
tb = '<tbody>' + ''.join(f'<tr><th>{r}</th>' + ''.join(f'<td style="font-size:23px">{x}</td>' for x in v) + '</tr>' for r, v in rec) + '</tbody>'
S_['recommend'] = sec('recommend', f'''<p class="k rise">Recommendation framework</p><h2 class="rise d1" style="margin-bottom:18px">Match the project to your objective, then verify before booking</h2>
<table class="ed rise d2" style="table-layout:fixed">{th}{tb}</table>''', 'sand',
'No project is best on every line. The lowest price per sq ft is not automatically the best value, and a strong developer does not guarantee price growth. Agree the objective, budget and cash flow first, then verify the last row before booking.',
'Yazan Al Jalamneh · Expora Realty · 050 500 4472')[1]

S_['contact'] = V3['contact']

# ---------- appendix
def app(id, title, body, note, label):
    return sec(id, f'<p class="k">Technical appendix</p><h2>{title}</h2>{body}', 'app', note, label)[1]
A = R['_assumptions']
arows = [('Booking date', A['booking_date'] + ' (all projects)', 'Assumption'), ('Value growth a year', 'Conservative 0% · base 3% · optimistic 6%, from today’s price', 'Assumption'),
         ('Rent growth', '2% a year', 'Assumption'), ('Vacancy', '3 months to first tenant, then fully let', 'Assumption'), ('Other running costs', '15% of rent', 'Assumption'),
         ('Selling costs', A['selling_costs'], 'Assumption'), ('Hold period', '5 years after handover (exit B)', 'Assumption'),
         ('Naseem', f'Price {N["sources"]["price"][4:]}; {N["sources"]["fees"][4:]}; rent {a(N["scen"]["cons"]["rent"])}/{a(N["scen"]["base"]["rent"])}/{a(N["scen"]["opt"]["rent"])}; service charge AED 15/sq ft', 'Listing + assumption'),
         ('The Wilds', f'Price and plan from Aldar offer; DLD waived; admin AED 4,200 assumed; rebate 2% at handover; rent {a(W["scen"]["cons"]["rent"])}/{a(W["scen"]["base"]["rent"])}/{a(W["scen"]["opt"]["rent"])}; service charge AED 18/sq ft', 'Quotation + assumption'),
         ('Downtown One', f'Unit 1605 quotation; DLD 4% + 4,200; rent {a(D["scen"]["cons"]["rent"])}/{a(D["scen"]["base"]["rent"])}/{a(D["scen"]["opt"]["rent"])}; service charge AED 15/sq ft', 'Quotation + rent contracts'),
         ('South Haven 2', f'Broker asking price; plan 10% + 5% + 5% + 1% × 80 assumed; handover Dec 2029 assumed; rent {a(H["scen"]["cons"]["rent"])}/{a(H["scen"]["base"]["rent"])}/{a(H["scen"]["opt"]["rent"])}; service charge AED 12/sq ft', 'Illustrative'),
         ('Golden Visa test', 'Unit price ≥ AED 2M: Naseem yes, The Wilds yes, Downtown One no, South Haven 2 no', 'Rule to confirm with ICP')]
S_['app-assump'] = app('app-assump', 'A1 · Model assumptions', '<table class="ap big"><thead><tr><th style="width:280px">Input</th><th>Value</th><th style="width:300px">Basis</th></tr></thead><tbody>' +
    ''.join(f'<tr><td><b>{x}</b></td><td>{y}</td><td>{z}</td></tr>' for x, y, z in arows) + '</tbody></table>',
    'Full workbook: Financial_Model_v4.xlsx (live formulas; blue cells are inputs).', 'Expora financial model v4 · 13 Dec 2026')

def compress(p):
    out, mon_ = [], [x for x in p['schedule']]
    # group consecutive equal monthly 1% payments
    i = 0
    while i < len(mon_):
        d, sh, v = mon_[i]
        if abs(sh - 0.01) < 1e-9:
            j = i; cnt = 0; last = d
            while j < len(mon_):
                if abs(mon_[j][1] - 0.01) < 1e-9:
                    cnt += 1; last = mon_[j][0]
                j += 1
            out.append((f'{mon(d)} – {mon(last)}', f'1% a month × {cnt}', f'{a(v)} each'))
            mon_ = [x for x in mon_ if abs(x[1] - 0.01) > 1e-9]
            continue
        out.append((mon(d), f'{sh*100:.0f}%', a(v)))
        i += 1
    return out
blocks = ''
for k, n in FN:
    p = R[k]
    rows_ = [(mon(p['schedule'][0][0]), 'Fees', a(p['fees']))] + compress(p)
    if p['rebate']:
        rows_.append((mon(p['handover']), 'Rebate 2%', '−' + a(p['rebate'])))
    blocks += f'<div><p class="lbl rule" style="color:var(--ink)">{n} · handover {mon(p["handover"])}</p><table class="ap mid"><tbody>' + ''.join(f'<tr><td style="width:150px">{x}</td><td>{y}</td><td style="text-align:right">{z}</td></tr>' for x, y, z in rows_) + '</tbody></table></div>'
S_['app-schedules'] = app('app-schedules', 'A2 · Dated payment schedules (AED)', f'<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:30px">{blocks}</div>',
    'Naseem and The Wilds instalment dates are assumed from published percentages. South Haven 2 is illustrative.', 'Expora financial model v4')

audit = [('Etihad Rail, Dubai', 'Station opened in Jebel Ali', 'Al Yalayis station, passenger services from 30 Sep 2026', 'Confirmed (press)', 'Gulf News; Time Out'),
         ('Metro Gold Line', 'Reaches Jebel Ali; close to The Wilds', 'Approved 22 Apr 2026; Al Ghubaiba → Jumeirah Golf Estates; target 9 Sep 2032; reported via Global Village', 'Corrected', 'Dubai Media Office; WAM; Khaleej Times'),
         ('DWC', 'Phase 1, 150m passengers by 2032', 'Same; second runway by end 2027', 'Confirmed', 'Dubai Media Office; Gulf News'),
         ('SHA Emirates', '2026; world’s largest SHA', 'Opening moved to 2028; “largest” not verified', 'Corrected', 'SHA statement via press, Sep 2026'),
         ('AlJurf size', '360 ha', '380 ha, 4.36 km canal (IMKAN website)', 'Corrected', 'IMKAN'),
         ('Naseem “only apartments”', 'Only apartments in villa community', 'Other apartment projects exist in AlJurf', 'Reworded', 'Property Finder'),
         ('Freehold', 'All four in freehold areas', 'Dubai three: yes. AlJurf: marketed freehold for all; zone status unconfirmed', 'To confirm', 'ADREC / DARI'),
         ('Golden Visa', 'AED 2M property qualifies', 'Threshold confirmed; off-plan counting rule conflicts across sources', 'To confirm', 'ICP; DLD'),
         ('Aldar promotion', '2% off, DLD free, service-charge waiver', 'DLD 4% waived; 2% rebate on handover; 1-yr AMC & DLP waivers; no service-charge waiver for The Wilds', 'Corrected', 'Aldar sheet 9 Nov 2026'),
         ('Project names', 'As advisor selected', 'Match developer documents', 'Confirmed', 'Brochures'),
         ('Handover dates', 'Q2–Q3 2028 / Jun 2030 / Dec 2029 / TBC', 'Same; DT1 is “anticipated”; SH2 not published', 'Confirmed / TBC', 'Developer documents'),
         ('Payment plans', 'DT1 80 months', 'Quotation: 70 months + four 5%; factbook: 75–80 months', 'Clarified', 'SO-563279; factbook'),
         ('Availability', 'Units available', 'Offers dated 9 Nov and 11 Dec 2026; DT1 valid one day', 'Re-check', 'Developer offers'),
         ('Amenities', 'As listed', 'Taken from developer brochures; not inspected', 'Developer claim', 'Brochures')]
S_['app-audit'] = app('app-audit', 'A3 · Factual audit', '<table class="ap"><thead><tr><th style="width:230px">Item</th><th style="width:330px">Previous deck</th><th>Finding</th><th style="width:170px">Status</th><th style="width:270px">Source</th></tr></thead><tbody>' +
    ''.join(f'<tr><td><b>{x}</b></td><td>{y}</td><td>{z}</td><td><b>{s_}</b></td><td>{w}</td></tr>' for x, y, z, s_, w in audit) + '</tbody></table>',
    'Checked 13 Dec 2026. “Press” means a secondary source; official statements are preferred where available.', 'Factual audit · checked 13 Dec 2026')

srcs = [('Aldar Live Promotions sheet (The Wilds prices, plan, promotion)', 'Developer document', '9 Nov 2026'),
        ('SAMANA sales offer SO-563279, unit 1605; Downtown One factbook and brochure', 'Developer document', '11 Dec 2026'),
        ('IMKAN Naseem AlJurf brochure; imkan.ae/projects/aljurf/naseem-aljurf', 'Developer', '13 Dec 2026'),
        ('SAMANA South Haven 2 brochure (EN)', 'Developer', '2026'),
        ('aldar.com/en/news-and-media/aldar-q4-fy-2025-financial-results', 'Audited results', 'Feb 2026'),
        ('mediaoffice.ae/en/news/2026/april/22-04/mohammed-bin-rashid-approves-dubai-metro-gold-line', 'Government', '22 Apr 2026'),
        ('khaleejtimes.com/uae/dubai-metro-gold-line-route-map-18-stations-new-interchanges-etihad-rail-link', 'Press', 'Apr 2026'),
        ('mediaoffice.ae/en/news/2024/april/28-04/al-maktoum-international-airport', 'Government', '28 Apr 2024'),
        ('whatson.ae/2026/09/al-maktoum-international-airport-to-get-second-runway-by-end-of-2027', 'Press', 'Sep 2026'),
        ('gulfnews.com/living-in-uae/transport/etihad-rail-officially-inaugurates-dubai-station-ahead-of-september-30-services-1.500690946', 'Press', 'Sep 2026'),
        ('theopeninglist.com/hotel/sha-emirates; dubaihaus.com/en/blog/sha-residences-emirates-al-jurf', 'Press', 'Sep 2026'),
        ('dubai-property-lab.pages.dev/markets/majan; /markets/jebel-ali-downtown (DLD data)', 'Transactions', 'May 2026'),
        ('khaleejtimes.com/business/dubai-south-home-sales-surpass-full-year-2025-by-27-reaching-12428-transactions-in-just-eight-months', 'Transactions (Anarock)', 'Sep 2026'),
        ('metropolitan.realestate … Dubai-South-Apartments-Q3-2026-Resale-Report-MPP.pdf', 'Transactions', 'Oct 2026'),
        ('famproperties.com/buildings/suburbia-podium; Property Finder rent transactions', 'Rent contracts', '2026'),
        ('propertyfinder.ae/en/area-insights/abu-dhabi/compounds-and-towers/ghantoot-aljurf-naseem-aljurf', 'Asking prices', 'Dec 2026'),
        ('zawya.com/en/business/real-estate/aldar-unveils-740-unit-wilds-residences-in-dubai-hvgdmtjw', 'Press', 'Feb 2026'),
        ('help.propertyfinder.ae … How-to-get-a-UAE-Golden-Visa-through-Dubai-property; ICP', 'Guidance', '2026'),
        ('Map data © OpenStreetMap contributors (ODbL)', 'Open data', '—')]
S_['app-sources'] = app('app-sources', 'A4 · Sources and verification dates', '<table class="ap"><thead><tr><th>Source (https:// omitted)</th><th style="width:240px">Type</th><th style="width:170px">Dated</th></tr></thead><tbody>' +
    ''.join(f'<tr><td>{e(x)}</td><td>{y}</td><td>{z}</td></tr>' for x, y, z in srcs) + '</tbody></table>',
    'All web sources checked 13 Dec 2026. Full links in Source_Register_v4.md.', 'Source register · checked 13 Dec 2026')

miss = [('Naseem AlJurf', 'IMKAN quotation: unit number, floor, view, price; who pays the 2% registration fee; title type (freehold zone); AlJurf rents; service charge; delivered-phase photos'),
        ('The Wilds', 'Unit number, floor and view of the quoted 3 BR; promotion still valid in December; written meaning of AMC and DLP waivers; service charge; admin fee'),
        ('Downtown One', 'Fresh quotation (SO-563279 was valid one day); orientation and view of 1605; assignment / resale rules before full payment; service charge'),
        ('South Haven 2', 'SAMANA quotation with unit, price, completion date and payment plan; service charge; DLD project status'),
        ('All projects', 'Golden Visa counting rule for off-plan (contract value vs amount paid); completed-project photographs from each developer; escrow account numbers'),
        ('Market', 'Resale transactions inside AlJurf; rent contracts for new 3 BR units in Wadi Al Safa; Dubai South supply schedule to 2030')]
S_['app-missing'] = app('app-missing', 'A5 · Missing data before a booking decision', '<table class="ap big"><thead><tr><th style="width:260px">Project</th><th>Still needed</th></tr></thead><tbody>' +
    ''.join(f'<tr><td><b>{x}</b></td><td style="font-size:23px">{y}</td></tr>' for x, y in miss) + '</tbody></table>',
    'Each item can change the numbers in this deck. Full checklist: Missing_Data_Checklist_v4.md.', 'Missing-data checklist · 13 Dec 2026')

mev = [('Majan', 'Median AED 1,504/sq ft; 6,192 sales in 12 months (+96%)', 'Transactions (DLD)', 'Dubai Property Lab; Property Finder', 'May 2026'),
       ('Majan', '3 BR average rent AED 130,000; listings 130–145k', 'Rent data / asking', 'Property Finder', '2026'),
       ('Downtown Jebel Ali', 'Average ≈ AED 1,326/sq ft, 466 sales', 'Transactions (DLD)', 'Dubai Property Lab', '2026'),
       ('Downtown Jebel Ali', 'Suburbia 2 BR: AED 68,250 (970 and 1,026 sq ft), AED 79,000 (1,207 sq ft)', 'Rent contracts', 'Property Finder', 'May 2026'),
       ('Dubai South', 'Average AED 1,656/sq ft, all homes; 12,428 sales Jan–Aug', 'Transactions', 'Anarock via Khaleej Times', 'Sep 2026'),
       ('Dubai South', 'Apartment resale average AED 1,401/sq ft', 'Transactions', 'Metropolitan', 'Q3 2026'),
       ('Dubai South', 'Average rent AED 82,063, all homes', 'Rent data', 'Anarock', 'Jan–Aug 2026'),
       ('Dubai South', 'Service charges ≈ AED 6–14/sq ft', 'Market data', 'Brokers', '2026'),
       ('AlJurf', 'Median asking ≈ AED 889/sq ft, mostly villas and plots', 'Asking prices', 'Property Finder', 'Dec 2026'),
       ('AlJurf', 'No apartment rent or resale evidence found', 'Gap', '—', 'Dec 2026'),
       ('Aldar', 'FY2025 revenue AED 33.8bn; net profit 8.8bn; backlog 71.7bn', 'Audited', 'Aldar', 'Feb 2026')]
S_['app-market'] = app('app-market', 'A6 · Market evidence', '<table class="ap big"><thead><tr><th style="width:230px">Area</th><th>Data point</th><th style="width:220px">Type</th><th style="width:300px">Source</th><th style="width:150px">Date</th></tr></thead><tbody>' +
    ''.join(f'<tr><td><b>{x}</b></td><td>{y}</td><td>{z}</td><td>{w}</td><td>{v}</td></tr>' for x, y, z, w, v in mev) + '</tbody></table>',
    'Asking prices and listings are not transactions and are labelled separately.', 'Market evidence · checked 13 Dec 2026')

ORDER = ['cover', 'summary', 'map', 'growth', 'ownership', 'developers',
         'naseem-a', 'mkt-aljurf', 'naseem-dev', 'naseem-g', 'unit-naseem',
         'wilds-a', 'mkt-wilds', 'wilds-dev', 'wilds-g', 'wilds-promo', 'unit-wilds',
         'dt1-a', 'mkt-jebelali', 'dt1-g', 'unit-dt1',
         'sh2-a', 'mkt-dubaisouth', 'sh2-g', 'unit-sh2',
         'fin-capital', 'fin-timeline', 'fin-yield', 'fin-coverage', 'fin-returns',
         'recommend', 'contact',
         'app-assump', 'app-schedules', 'app-audit', 'app-sources', 'app-missing', 'app-market']
assert set(ORDER) == set(S_), set(S_) ^ set(ORDER)

if __name__ == '__main__':
    os.makedirs(P + 'slides', exist_ok=True)
    old = set(f[:-5] for f in os.listdir(P + 'slides'))
    for f in os.listdir(P + 'slides'):
        os.remove(P + 'slides/' + f)
    nmain = ORDER.index('contact') + 1
    for i, id in enumerate(ORDER, 1):
        n = f'{i:02d}' if i <= nmain else f'A{i - nmain}'
        open(P + f'slides/{id}.html', 'w').write(S_[id].replace('{n}', n))
    open(P + 'deck.css', 'w').write(CSS.strip() + '\n')
    d = json.load(open(P + 'deck.json'))
    d['order'] = ORDER
    d['title'] = 'UAE Investment Proposal — December 2026'
    d['sections'] = {'s1': {'description': 'Summary, location, infrastructure status, ownership and developers.', 'start': 'cover'},
                     's2': {'description': 'Each project: the offer, area and market evidence, life there, and a unit profile.', 'start': 'naseem-a'},
                     's3': {'description': 'Financial intelligence: cash needed, timing, yields, rent coverage, returns.', 'start': 'fin-capital'},
                     's4': {'description': 'Recommendation framework and contact.', 'start': 'recommend'},
                     's5': {'description': 'Technical appendix: assumptions, schedules, audit, sources, missing data, market evidence.', 'start': 'app-assump'}}
    json.dump(d, open(P + 'deck.json', 'w'), ensure_ascii=False)
    json.dump(sorted(old - set(ORDER)), open(S + 'gen/removed_v4.json', 'w'))
    print(len(ORDER), 'slides; removed:', sorted(old - set(ORDER)))
