"""Second deck: available 1 BR / 2 BR units, prices and payment plans, with the financial pages.
Same identity as the main proposal. Numbers come from proposal/units/results_units.json and availability.json."""
import json, os, datetime as dt

S = '/tmp/claude-0/s/086188888755/scratchpad/'
g = {'__name__': 'v4lib'}
exec(open(S + 'gen/v4.py').read(), g)
sec, img, e, LOGO, CSS = g['sec'], g['img'], g['e'], g['LOGO'], g['CSS']
a, m, pc, tag = g['a'], g['m'], g['pc'], g['tag']
U = '/home/user/yazan/proposal/units/'
R = json.load(open(U + 'results_units.json'))
AV = json.load(open(U + 'availability.json'))
P = S + 'final/project_units/'
COL = {'naseem': '#E2B964', 'wilds': '#86C9A6', 'dt1': '#72B4E3', 'sh2': '#E8917A'}
COLL = {'naseem': '#B07F1E', 'wilds': '#3D8A63', 'dt1': '#2F79AE', 'sh2': '#B8573F'}
SAMPLES = ['naseem1', 'naseem2', 'wilds1', 'wilds2', 'dt1_1', 'dt1_2', 'sh2_1']
PROJ = lambda k: k.rstrip('12').rstrip('_')
LAB = 'Available units, prices & payment plans · December 2026'

CSS += r"""
table.pl { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
table.pl th, table.pl td { padding: 6px 10px; font-size: 18px; line-height: 1.25; text-align: left; color: var(--body); border-bottom: 1px solid var(--line); white-space: nowrap; }
table.pl th { font: 700 14px/1.2 'Inter', Arial, sans-serif; color: var(--ink); text-transform: uppercase; letter-spacing: .04em; border-bottom: 2px solid var(--ink); }
table.pl td.r, table.pl th.r { text-align: right; }
table.pl tr.pick td { background: #F6EBD6; color: var(--ink); font-weight: 700; }
table.pl.sm th, table.pl.sm td { font-size: 16px; padding: 4px 8px; }
.colh { font: 700 22px/1.2 'Plus Jakarta Sans', Arial, sans-serif; color: var(--ink); margin: 0 0 8px; }
"""

def s(id, body, cls='', note='', label=None, fs=''):
    return sec(id, body, cls, note, label or LAB, fs)[1]

S_ = {}
# ---------- cover
S_['u-cover'] = s('u-cover', f'''<div class="bg fadein" style="background-image:url({img('n_canal')})"></div><div class="shade"></div>
<div style="position:relative;margin-top:auto;margin-bottom:40px;max-width:1250px">
<p class="k rise" style="display:inline-block;color:#F1D9A8;background:rgba(8,32,37,.62);padding:6px 16px;border-radius:8px">Companion to the investment proposal · December 2026</p>
<h1 class="rise d1" style="color:#fff">Available Units, Prices and Payment Plans</h1>
<p class="rise d2" style="color:#E4EEEF;margin-top:28px;font-size:30px">One- and two-bedroom apartments in Naseem AlJurf, The Wilds Residences, SAMANA Downtown One and SAMANA South Haven 2</p>
<p class="rise d3" style="color:#fff;margin-top:48px;font-size:28px"><b>Yazan Al Jalamneh</b> · Expora Realty · 050 500 4472</p></div>''', 'dark',
'Prices and availability from developer lists. Inventory changes daily: confirm the unit with the developer before reserving.', 'Expora Realty · Private & confidential')

# ---------- at a glance
INFO = {'naseem': ('Naseem AlJurf', 'IMKAN · AlJurf, Abu Dhabi', 'Q2–Q3 2028', '40 / 60', '10% · 30% construction · 60% at handover', 'Abu Dhabi registration 2%', 'IMKAN availability list'),
        'wilds': ('The Wilds Residences', 'Aldar × Dubai Holding · Dubai', 'June 2030', '50 / 50', '10% · 40% construction · 50% at handover', '4% DLD waived (Aldar offer) · 2% back at handover', 'Aldar price book, inventory 30 Oct 2026'),
        'dt1': ('SAMANA Downtown One', 'SAMANA · Downtown Jebel Ali', 'Dec 2029', '65 / 35', '10% · 1% a month × 70 · four × 5%', 'DLD 4% + AED 4,200', 'SAMANA inventory 7 Dec 2026'),
        'sh2': ('SAMANA South Haven 2', 'SAMANA · Dubai South', 'Sep 2029', '≈ 64 / 36', '10% · 5% · 5% · 1% a month × 80 (to confirm)', 'DLD 4% + AED 4,200', 'SAMANA inventory 7 Dec 2026')}
def rng(k, b):
    st = R['_avail'][k][str(b)]
    if not st:
        return '<span class="s">None available</span>'
    psf = f'<br><span class="s">AED {a(st["psf_min"])}–{a(st["psf_max"])}/sq ft</span>' if st['psf_min'] else '<br><span class="s">area not on list</span>'
    return f'<b>{st["n"]} units</b> · AED {m(st["min"])}–{m(st["max"])}{psf}'
rows = ''.join(f'''<tr><td><div style="height:6px;width:60px;background:{COLL[k]};border-radius:3px;margin-bottom:10px"></div><b style="color:var(--ink);font-size:24px">{INFO[k][0]}</b><br><span class="s">{INFO[k][1]}</span></td>
<td>{rng(k, 1)}</td><td>{rng(k, 2)}</td><td><b>{INFO[k][2]}</b></td><td><b>{INFO[k][3]}</b><br><span class="s">{INFO[k][4]}</span></td><td>{INFO[k][5]}</td></tr>''' for k in ['naseem', 'wilds', 'dt1', 'sh2'])
S_['u-glance'] = s('u-glance', f'''<p class="k rise">At a glance</p><h2 class="rise d1" style="margin-bottom:22px">What is available today, and how it is paid</h2>
<table class="ed rise d2"><thead><tr><th style="width:340px">Project</th><th>1 bedroom</th><th>2 bedroom</th><th style="width:170px">Handover</th><th style="width:330px">Payment plan</th><th style="width:260px">Fees on top</th></tr></thead><tbody>{rows}</tbody></table>
<p class="s rise d3" style="margin-top:22px">South Haven 2 has only 1-bedroom units left. Naseem’s list gives no unit areas, so price per sq ft is not shown for it.</p>''', '',
'Sources: IMKAN availability list; Aldar price book (23 Nov 2026, inventory retained from 30 Oct) and Aldar offer of 9 Nov 2026; SAMANA inventory of 7 Dec 2026 with 15% discount applied.')

# ---------- price lists
def plist(id, k, kick, title, cols, rowsfn, groups, note, picks, sm=False):
    blocks = ''
    for head, units in groups:
        th = ''.join(f'<th class="{c}">{h}</th>' for h, c in cols)
        tr = ''.join(f'<tr class="{"pick" if u["unit"] in picks else ""}">' + ''.join(f'<td class="{c}">{v}</td>' for (h, c), v in zip(cols, rowsfn(u))) + '</tr>' for u in units)
        blocks += f'<div><p class="colh">{head}</p><table class="pl{" sm" if sm else ""}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
    n = len(groups)
    return s(id, f'''<p class="k rise">{kick}</p><h2 class="rise d1" style="margin-bottom:18px;font-size:48px">{title}</h2>
<div class="rise d2" style="display:grid;grid-template-columns:repeat({n},minmax(0,1fr));gap:36px;align-items:start">{blocks}</div>''', 'app', note)

def chunks(l, n):
    k = -(-len(l) // n)
    return [l[i:i + k] for i in range(0, len(l), k)]

na = sorted(AV['naseem'], key=lambda u: (u['beds'], u['price']))
n1, n2 = [u for u in na if u['beds'] == 1], [u for u in na if u['beds'] == 2]
n2a, n2b = chunks(n2, 2)
S_['u-naseem-list'] = plist('u-naseem-list', 'naseem', 'Naseem AlJurf · IMKAN availability', f'{len(n1)} one-bedroom and {len(n2)} two-bedroom apartments available',
    [('Unit', ''), ('Type', ''), ('View', ''), ('Price AED', 'r')], lambda u: [u['unit'], u['type'], u['view'].replace(' View', ''), a(u['price'])],
    [(f'1 bedroom · {len(n1)}', n1), (f'2 bedroom · {len(n2)}', n2a), ('2 bedroom, continued', n2b)],
    'Areas are not on the IMKAN list: request the unit area and floor plan. Highlighted rows are the sample units used in the cost examples.', {R['naseem1']['unit_no'], R['naseem2']['unit_no']}, sm=True)

wi = sorted(AV['wilds'], key=lambda u: (u['beds'], u['price']))
S_['u-wilds-list'] = plist('u-wilds-list', 'wilds', 'The Wilds Residences · Aldar availability', f'{sum(u["beds"] == 1 for u in wi)} one-bedroom and {sum(u["beds"] == 2 for u in wi)} two-bedroom apartments listed',
    [('Unit', ''), ('Area m²', 'r'), ('Area sq ft', 'r'), ('Price AED', 'r'), ('AED/sq ft', 'r')],
    lambda u: [u['unit'], f'{u["sqm"]:.2f}', a(u['sqft']), a(u['price']), a(u['price'] / u['sqft'])],
    [('1 bedroom', [u for u in wi if u['beds'] == 1]), ('2 bedroom', [u for u in wi if u['beds'] == 2])],
    'Aldar price book of 23 Nov 2026 (inventory retained from 30 Oct 2026); views not supplied. Units B2-02-04 and B2-04-11 are priced identically in Aldar’s offer of 9 Nov 2026. Reconfirm availability.',
    {'B2-02-04', 'B2-04-11'})

def vshort(v):
    return v.replace(' View', '').replace(' view', '')
dl = sorted(AV['dt1'], key=lambda u: (u['beds'], u['price'], u['unit']))
d1, d2 = [u for u in dl if u['beds'] == 1], [u for u in dl if u['beds'] == 2]
c = chunks(d1, 3)
S_['u-dt1-list'] = plist('u-dt1-list', 'dt1', 'SAMANA Downtown One · SAMANA inventory 7 Dec 2026', f'{len(d1)} one-bedroom and {len(d2)} two-bedroom apartments available',
    [('Unit', ''), ('Sq ft', 'r'), ('Price AED', 'r'), ('/sq ft', 'r'), ('View', '')],
    lambda u: [u['unit'] + (' · S' if '+ S' in u['type'] else ''), a(u['sqft']), a(u['price']), a(u['psf']), vshort(u['view'])],
    [(f'1 bedroom · {len(d1)}', c[0]), ('1 bedroom, continued', c[1]), ('1 bedroom, continued', c[2]), (f'2 bedroom · {len(d2)}', d2)],
    'Prices after SAMANA’s 15% discount. Floor = first digits of the unit number (e.g. 1605 = 16th floor). “S” = with store. Unit 1605 is the unit quoted on 11 Dec 2026.',
    {R['dt1_1']['unit_no'], R['dt1_2']['unit_no']}, sm=True)

sl = sorted(AV['sh2'], key=lambda u: (u['price'], u['unit']))
c = chunks(sl, 2)
S_['u-sh2-list'] = plist('u-sh2-list', 'sh2', 'SAMANA South Haven 2 · SAMANA inventory 7 Dec 2026', f'{len(sl)} one-bedroom apartments available; no two-bedroom units left',
    [('Unit', ''), ('Floor', ''), ('Sq ft', 'r'), ('Price AED', 'r'), ('AED/sq ft', 'r'), ('View', '')],
    lambda u: [u['unit'], u['floor'], a(u['sqft']), a(u['price']), a(u['psf']), vshort(u['view'])],
    [('1 bedroom', c[0]), ('1 bedroom, continued', c[1])],
    'Prices after SAMANA’s 15% discount. Handover September 2029 per the SAMANA inventory.', {R['sh2_1']['unit_no']}, sm=True)

# ---------- payment plan + cost examples
def plan(id, k, ph, kick, title, segs, plan_note, keys, extra=''):
    bar = ''.join(f'<div style="width:{w}%;background:{c};color:{tc};display:flex;flex-direction:column;justify-content:center;padding:0 16px"><b style="font:700 30px/1 \'Plus Jakarta Sans\',Arial">{p}</b><span style="font-size:17px;margin-top:6px">{t}</span></div>' for w, c, tc, p, t in segs)
    def col(key):
        r = R[key]
        during = r['before_handover'] - r['cash_today']
        rows_ = [('Unit', f'{r["unit_no"]}'), ('Type', r['unit'].replace('apartment', 'apt')),
                 ('Price', f'AED {a(r["price"])}'), ('Fees at booking', f'AED {a(r["fees"])}'),
                 ('<b>Paid at booking</b>', f'<b>AED {a(r["cash_today"])}</b>'), ('During construction', f'AED {a(during)}'),
                 ('At handover', f'AED {a(r["at_handover"])}' + (f' <span class="s">(−{a(r["rebate"])} rebate)</span>' if r['rebate'] else '')),
                 ('After handover', 'None' if not r['after_handover'] else f'AED {a(r["after_handover"])} <span class="s">over {r["after_handover_years"]:.1f} yrs</span>'),
                 ('<b>Total cost</b>', f'<b>AED {a(r["total_cost"])}</b>')]
        return f'<div><p class="colh">{r["short"].split(" ")[-2] + " " + r["short"].split(" ")[-1]} · lowest-priced example</p><table class="ed"><tbody>' + ''.join(f'<tr><th style="width:250px">{x}</th><td class="tn">{y}</td></tr>' for x, y in rows_) + '</tbody></table></div>'
    cols_ = ''.join(col(x) for x in keys)
    return s(id, f'''<div class="ph fadein" style="left:0;top:0;width:430px;height:1080px;background-image:url({img(ph)})"></div>
<div style="margin-left:380px;margin-top:auto;margin-bottom:auto"><p class="k rise">{kick}</p><h2 class="rise d1" style="font-size:48px;margin-bottom:22px">{title}</h2>
<div class="rise d2" style="display:flex;height:96px;border-radius:8px;overflow:hidden;gap:3px">{bar}</div>
<p class="s rise d2" style="margin-top:10px">{plan_note}</p>
<div class="rise d3" style="display:grid;grid-template-columns:repeat({len(keys)},minmax(0,1fr));gap:40px;margin-top:24px">{cols_}</div>{extra}</div>''', '', '', None, 'left:476px')

S1, S2, S3 = '#0D4C57', '#2C6E78', '#E6DDCF'
S_['u-naseem-plan'] = plan('u-naseem-plan', 'naseem', 'n_beach', 'Naseem AlJurf · Payment plan', 'Pay 40% while it is built, 60% at handover',
    [(10, S1, '#fff', '10%', 'signing'), (30, S2, '#fff', '30%', 'during construction'), (60, S3, '#142629', '60%', 'at handover · nothing after')],
    'IMKAN 40:60 plan. Abu Dhabi registration 2% at signing (who pays it: to confirm). Areas not on the list.', ['naseem1', 'naseem2'])
S_['u-wilds-plan'] = plan('u-wilds-plan', 'wilds', 'w_stream', 'The Wilds Residences · Payment plan', 'Half during construction, half at handover',
    [(10, S1, '#fff', '10%', 'booking'), (40, S2, '#fff', '40%', 'during construction'), (50, S3, '#142629', '50%', 'at handover · nothing after')],
    'Aldar offer of 9 Nov 2026: 10/40/50, DLD 4% waived, 2% rebate at handover, valid while units last. The price book shows a 65/35 factsheet plan with 5% down: the current offer governs.', ['wilds1', 'wilds2'])
S_['u-dt1-plan'] = plan('u-dt1-plan', 'dt1', 'd_tower', 'SAMANA Downtown One · Payment plan', '65% before handover, 35% in monthly payments after',
    [(10, S1, '#fff', '10%', 'booking'), (55, S2, '#fff', '55%', '1% a month + four 5% payments'), (35, S3, '#142629', '35%', '1% a month after handover')],
    'Structure of SAMANA quotation SO-563279 (11 Dec 2026): 10% down, 1% a month for 70 months, plus 5% at months 6, 12, 18 and 24. DLD 4% + AED 4,200 at booking.', ['dt1_1', 'dt1_2'])
S_['u-sh2-plan'] = plan('u-sh2-plan', 'sh2', 's_aerial', 'SAMANA South Haven 2 · Payment plan', 'Small monthly payments, about a third after handover',
    [(10, S1, '#fff', '10%', 'booking'), (54, S2, '#fff', '≈ 54%', '5% + 5% + 1% a month'), (36, S3, '#142629', '≈ 36%', '1% a month after handover')],
    'SAMANA’s standard structure (10% + 5% + 5% + 1% a month × 80) is assumed: SAMANA has not issued a plan for South Haven 2. Handover Sep 2029 per inventory.', ['sh2_1'],
    '<div class="verdict rise d4" style="margin-top:26px"><p class="lbl" style="color:var(--gold)">To confirm with SAMANA</p><p style="font-size:22px;margin-top:4px">The payment plan for South Haven 2. All other figures on this page come from the SAMANA inventory.</p></div>')

# ---------- Aldar promotion on both units
pr = R['_promo']
def prow(lbl, f):
    return f'<tr><td>{lbl}</td>' + ''.join(f'<td>{f(pr[k])}</td>' for k in ('wilds1', 'wilds2')) + '</tr>'
pt = ''.join([prow('Price', lambda p: a(p['price'])),
              prow('Paid at booking, standard terms', lambda p: a(p['standard']['cash_today'])),
              prow('Paid at booking, with offer', lambda p: a(p['promo']['cash_today'])),
              prow('DLD 4% waived · certain at booking', lambda p: f'<span style="color:#86C9A6">{a(p["saving_confirmed"])}</span>'),
              prow('2% rebate at handover · conditional', lambda p: f'<span style="color:#E2B964">{a(p["saving_conditional"])}</span>'),
              '<tr class="hl">' + '<td>Total saving</td>' + ''.join(f'<td>{a(pr[k]["saving_total"])} <span style="font-weight:400;color:rgba(255,255,255,.6)">({pc(pr[k]["saving_pct"])})</span></td>' for k in ('wilds1', 'wilds2')) + '</tr>'])
S_['u-wilds-promo'] = s('u-wilds-promo', f'''<p class="k rise">The Wilds · Aldar offer on the 1 BR and 2 BR</p>
<h2 class="rise d1" style="margin-bottom:26px">The offer saves 6% of the price; two-thirds of it at booking</h2>
<table class="ft rise d2" style="max-width:1300px"><tr><th>AED</th><th>1 BR · {R['wilds1']['unit_no']}</th><th>2 BR · {R['wilds2']['unit_no']}</th></tr>{pt}</table>
<p class="rise d3" style="font-size:22px;margin-top:26px;max-width:1500px">Also on the sheet: 1-year AMC and DLP waivers, value not stated and not counted. Offer dated 9 Nov 2026, “valid while units last”, non-binding until the SPA: confirm it still applies before booking.</p>''', 'fin',
'Standard terms = same price with 4% DLD paid by the buyer. Admin fee AED 4,200 assumed in both cases.', 'Source: Aldar Live Promotions sheet, 9 Nov 2026 · Expora model')

# ---------- financial pages for the 7 sample units
NAMES = {k: R[k]['short'] for k in SAMPLES}
mxt = max(R[k]['before_handover'] + R[k]['at_handover'] + R[k]['after_handover'] for k in SAMPLES)
def seg(w, c, t, dark=False):
    return f'<div style="width:{w:.2f}%;background:{c};color:{"#fff" if dark else "#0E1F22"};display:flex;align-items:center;padding:0 8px;font:600 17px/1 Inter,Arial;white-space:nowrap;overflow:hidden">{t}</div>'
fr = ''
for k in SAMPLES:
    p = R[k]; pj = PROJ(k)
    parts = [(p['cash_today'], '#E9F0F0', False), (p['before_handover'] - p['cash_today'], COL[pj], False), (p['at_handover'], '#5E7B80', True), (p['after_handover'], '#2E4549', True)]
    tot = sum(x for x, _, _ in parts)
    bars = ''.join(seg(100 * x / mxt, c, m(x) if 100 * x / mxt > 5 else '', d) for x, c, d in parts if x > 0)
    fr += f'''<div style="display:grid;grid-template-columns:300px minmax(0,1fr) 170px;gap:24px;align-items:center">
<div><h3 style="font-size:24px">{NAMES[k]}</h3><p style="font-size:17px;color:rgba(255,255,255,.6)">unit {p["unit_no"]}</p></div>
<div style="display:flex;height:44px;border-radius:5px;overflow:hidden;gap:2px">{bars}</div><p class="tn" style="font:700 24px/1 'Plus Jakarta Sans',Arial;color:#fff;text-align:right">AED {m(tot)}</p></div>'''
leg = ''.join(f'<span style="display:inline-flex;align-items:center;gap:10px;font-size:19px;color:#D6E2E3;margin-right:28px"><span style="width:20px;height:20px;border-radius:4px;background:{c}"></span>{t}</span>' for c, t in [('#E9F0F0', 'Paid at booking, incl. fees'), ('linear-gradient(90deg,#E2B964,#86C9A6,#72B4E3,#E8917A)', 'During construction'), ('#5E7B80', 'At handover'), ('#2E4549', 'After handover')])
S_['u-fin-capital'] = s('u-fin-capital', f'''<p class="k rise">Numbers · 1 of 4</p><h2 class="rise d1" style="margin-bottom:24px">How the cash is spread, unit by unit</h2>
<div class="rise d2" style="display:flex;flex-direction:column;gap:16px">{fr}</div><div class="rise d3" style="margin-top:22px">{leg}</div>''', 'fin',
'Lowest-priced available unit of each type (The Wilds: the two units priced in Aldar’s offer). Fees included. The Wilds rebate (2%) is paid back at handover and is not netted here.', 'Expora model · same method as the main proposal')

yr = ''
for k in SAMPLES:
    p = R[k]; sc = p['scen']
    ev = p['sources']['rent'][:3]
    lab = {'[A]': tag('as'), '[M]': tag('rd')}[ev]
    yr += f'''<tr><td>{NAMES[k]}<div style="margin-top:4px">{lab}</div></td><td>{a(p['price'])}</td><td>{a(sc['cons']['rent'])} / <b>{a(sc['base']['rent'])}</b> / {a(sc['opt']['rent'])}</td>
<td>{a(p['service_charge'])}</td><td>{pc(sc['cons']['gross_yield'])} / <b>{pc(sc['base']['gross_yield'])}</b> / {pc(sc['opt']['gross_yield'])}</td><td><b>{pc(sc['base']['net_yield'])}</b></td></tr>'''
S_['u-fin-yield'] = s('u-fin-yield', f'''<p class="k rise">Numbers · 2 of 4</p><h2 class="rise d1" style="margin-bottom:20px">Rent and yield for each sample unit</h2>
<table class="ft rise d2"><tr><th>Unit · rent evidence</th><th>Price AED</th><th>Annual rent AED · cons / base / opt</th><th>Service charge</th><th>Gross yield</th><th>Net yield, base</th></tr>{yr}</table>''', 'fin',
'Net yield = (rent − 15% running costs − service charge) ÷ total cost. Rents: Majan 1 BR ≈ AED 60k, 2 BR ≈ 85k; Downtown Jebel Ali 1 BR contracts 49–68k, 2 BR 68–79k; Dubai South 1 BR ≈ 50k. AlJurf: no evidence, assumption only. Naseem service charge on an assumed area.',
'Rent evidence: Property Finder, Bhomes · Aldar service charge AED 21.53/sq ft (price book)')

def covrow(k):
    p = R[k]; b = p['scen']['base']; inst, rent = b['inst_yr1'], b['net_rent']; w = 1000
    return f'''<div style="display:grid;grid-template-columns:300px {w}px minmax(0,1fr);gap:24px;align-items:center">
<div><h3 style="font-size:25px">{NAMES[k]}</h3><p style="font-size:17px;color:rgba(255,255,255,.6)">Instalments AED {a(inst)} a year</p></div>
<div style="display:flex;height:56px;border-radius:5px;overflow:hidden"><div style="width:{w * rent / inst:.0f}px;background:{COL[PROJ(k)]};color:#0E1F22;display:flex;align-items:center;padding:0 10px;font:700 18px/1 Inter,Arial;white-space:nowrap">Net rent {a(rent)}</div>
<div style="flex:1;background:repeating-linear-gradient(135deg,#2E4549 0 10px,#273B3F 10px 20px);display:flex;align-items:center;padding:0 14px;font:700 18px/1 Inter,Arial;color:#fff">You fund AED {a(b['shortfall_yr1'])} · ≈ {a(b['shortfall_yr1'] / 12)} a month</div></div>
<p class="tn" style="font:700 36px/1 'Plus Jakarta Sans',Arial;color:#fff">{pc(b['cover'], 0)}<span style="font-size:18px;font-weight:500;color:rgba(255,255,255,.6)"> covered</span></p></div>'''
S_['u-fin-coverage'] = s('u-fin-coverage', f'''<p class="k rise">Numbers · 3 of 4</p><h2 class="rise d1" style="margin-bottom:12px">After handover, the rent covers about a third of SAMANA’s instalments</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:36px;max-width:1500px">First full year of rent after handover, base case. Naseem and The Wilds are fully paid at handover, so they have no instalments to cover.</p>
<div class="rise d2" style="display:flex;flex-direction:column;gap:28px">{covrow('dt1_1')}{covrow('dt1_2')}{covrow('sh2_1')}</div>''', 'fin',
'Coverage = net rent in months 4–15 after handover ÷ instalments due in the same months. South Haven 2 plan assumed.', 'Expora model')

rr = ''
for k in SAMPLES:
    p = R[k]; sc = p['scen']
    rr += f'''<tr><td>{NAMES[k]}</td><td>AED {m(p['breakeven_value'])} <span style="color:rgba(255,255,255,.55)">(+{pc(p['breakeven_pct'])})</span></td>
<td>{pc(sc['cons']['exitA']['irr'])} / <b>{pc(sc['base']['exitA']['irr'])}</b> / {pc(sc['opt']['exitA']['irr'])}</td>
<td>{pc(sc['cons']['exitB']['irr'])} / <b>{pc(sc['base']['exitB']['irr'])}</b> / {pc(sc['opt']['exitB']['irr'])}</td><td>{a(sc['base']['exitB']['profit'])}</td></tr>'''
S_['u-fin-returns'] = s('u-fin-returns', f'''<p class="k rise">Numbers · 4 of 4</p><h2 class="rise d1" style="margin-bottom:12px">Returns in three scenarios, none guaranteed</h2>
<p class="rise d1" style="font-size:24px;margin-bottom:22px;max-width:1550px">Values grow 0% / 3% / 6% a year from today’s price. With no growth, every unit loses money if sold at handover.</p>
<table class="ft rise d2" style="table-layout:fixed"><colgroup><col style="width:300px"><col style="width:330px"><col><col><col style="width:220px"></colgroup>
<tr><th>Unit</th><th>Break-even sale price at handover</th><th>Sell at handover · IRR</th><th>Rent 5 yrs, then sell · IRR</th><th>Profit, base AED</th></tr>{rr}</table>''', 'fin',
'IRR from dated monthly cash flows, booking assumed 15 Jan 2027. Exit A: sell at handover; the buyer takes over any balance. Exit B: let from 3 months after handover, sell after 5 years. Selling costs 2% + AED 5,000.',
'Expora model · scenarios cons 0% / base 3% / opt 6% a year')

# ---------- notes and contact
notes = [('Availability', 'IMKAN list (undated); Aldar price book 23 Nov 2026 with inventory retained from 30 Oct 2026; SAMANA inventory 7 Dec 2026. Inventory changes daily.'),
         ('Prices', 'SAMANA prices include its 15% discount. Aldar 1 BR B2-02-04 and 2 BR B2-04-11 match the Aldar offer of 9 Nov 2026.'),
         ('Areas', 'Naseem areas are not on the IMKAN list; the model uses 700 sq ft (1 BR) and 1,281 sq ft (2 BR) for service charge only.'),
         ('Plans', 'Naseem 40:60 (IMKAN); The Wilds 10/40/50 (Aldar offer); Downtown One per quotation SO-563279; South Haven 2 assumed SAMANA standard.'),
         ('Fees', 'Abu Dhabi registration 2% (payer to confirm); Dubai DLD 4% + AED 4,200 admin; DLD waived on The Wilds under the Aldar offer.'),
         ('Model', 'Booking 15 Jan 2027; running costs 15% of rent; rent growth 2% a year; 3 months to first tenant; selling costs 2% + AED 5,000.'),
         ('Golden Visa', 'Of the sample units, only The Wilds 2 BR (AED 2.58M) reaches AED 2M. Naseem 2 BR units top out at AED 2.37M.')]
S_['u-notes'] = s('u-notes', '<p class="k">Notes</p><h2>Sources and assumptions</h2><table class="ap big"><tbody>' + ''.join(f'<tr><td style="width:220px"><b>{x}</b></td><td>{y}</td></tr>' for x, y in notes) + '</tbody></table>', 'app',
                  'Checked 14 Dec 2026')
S_['u-contact'] = g['S_']['contact'].replace('{n}', '{n}')

ORDER = ['u-cover', 'u-glance', 'u-naseem-list', 'u-naseem-plan', 'u-wilds-list', 'u-wilds-plan', 'u-wilds-promo',
         'u-dt1-list', 'u-dt1-plan', 'u-sh2-list', 'u-sh2-plan', 'u-fin-capital', 'u-fin-yield', 'u-fin-coverage', 'u-fin-returns', 'u-notes', 'u-contact']

if __name__ == '__main__':
    import shutil
    os.makedirs(P + 'slides', exist_ok=True)
    for f in os.listdir(P + 'slides'):
        os.remove(P + 'slides/' + f)
    for i, id in enumerate(ORDER, 1):
        open(P + f'slides/{id}.html', 'w').write(S_[id].replace('{n}', f'{i:02d}').replace('id="contact"', 'id="u-contact"'))
    open(P + 'deck.css', 'w').write(CSS.strip() + '\n')
    d = json.load(open(S + 'final/project_v3_backup/deck.json'))
    d['order'] = ORDER
    d['cover'] = 'u-cover'
    d['title'] = 'Available Units, Prices & Payment Plans — December 2026'
    d['sections'] = {'s1': {'description': 'Cover and summary of availability.', 'start': 'u-cover'},
                     's2': {'description': 'Each project: price list and payment plan with cost examples.', 'start': 'u-naseem-list'},
                     's3': {'description': 'Cash, yield, rent coverage and returns for the sample units.', 'start': 'u-fin-capital'},
                     's4': {'description': 'Sources, assumptions and contact.', 'start': 'u-notes'}}
    json.dump(d, open(P + 'deck.json', 'w'), ensure_ascii=False)
    print(len(ORDER))
