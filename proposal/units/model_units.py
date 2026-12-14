"""Financial model for 1 BR and 2 BR units from the developers' availability lists (Dec 2026).
Re-uses the logic of ../model/model_v4.py (same scenarios, exits, fees and IRR method) on seven
sample units: the lowest-priced available unit of each type in each project.
Source tags: [Q] quotation/offer · [D] developer document · [M] market evidence · [A] assumption.
Run: python3 model_units.py  ->  results_units.json
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model'))
import model_v4 as M

AV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'availability.json')))
low = lambda k, b: min((u for u in AV[k] if u['beds'] == b), key=lambda u: u['price'])

def naseem_sched():   # [D] IMKAN 40:60 — 10% signing, 30% construction, 60% completion; [A] 30% as six 5% payments
    return [(0, .10)] + [(m, .05) for m in (3, 6, 9, 12, 15, 18)] + [(19, .60)]
def wilds_sched():    # [Q] Aldar offer 9 Nov 2026 — 10% booking, 40% construction, 50% handover
    return [(0, .10)] + [(m, .05) for m in (11, 14, 17, 20, 23, 26, 29, 32)] + [(41, .50)]
def dt1_sched():      # [Q] SAMANA SO-563279 — 10% + 1% x 70 months + 5% at months 6, 12, 18, 24
    return sorted([(0, .10)] + [(m, .01) for m in range(1, 71)] + [(m, .05) for m in (6, 12, 18, 24)])
def sh2_sched():      # [A] SAMANA standard structure (factbook): 10% + 5% (m6) + 5% (m12) + 1% x 80 months
    return sorted([(0, .10), (6, .05), (12, .05)] + [(m, .01) for m in range(1, 81)])

n1, n2 = low('naseem', 1), low('naseem', 2)
w1 = next(u for u in AV['wilds'] if u['unit'] == 'B2-02-04')   # unit priced in the Aldar offer of 9 Nov 2026
w2 = next(u for u in AV['wilds'] if u['unit'] == 'B2-04-11')   # lowest 2 BR, also priced in that offer
d1, d2, s1 = low('dt1', 1), low('dt1', 2), low('sh2', 1)

NASEEM = dict(developer='IMKAN', emirate='Abu Dhabi', fee_pct=.02, fee_fixed=0, rebate_pct=0, handover_m=19, sched=naseem_sched(),
              fee_note='[A] Abu Dhabi registration 2%, assumed paid by buyer', plan_src='[D] IMKAN 40:60', sc_psf=15,
              sc_src='[A] no published rate', rent_src='[A] no apartment rent evidence in AlJurf')
WILDS = dict(developer='Aldar × Dubai Holding', emirate='Dubai', fee_pct=0, fee_fixed=4_200, rebate_pct=.02, handover_m=41, sched=wilds_sched(),
             fee_note='[D] 4% DLD waived (Aldar offer 9 Nov 2026); [A] AED 4,200 admin', plan_src='[Q] Aldar offer 50/50', sc_psf=21.53,
             sc_src='[D] Aldar price book, anticipated AED 21.53/sq ft')
SAM = dict(developer='SAMANA', emirate='Dubai', fee_pct=.04, fee_fixed=4_200, rebate_pct=0, sc_psf=15,
           fee_note='[D] DLD 4% + AED 4,200 admin', sc_src='[A] building rate not published')
M.P = {
 'naseem1': dict(NASEEM, name='Naseem AlJurf', short='Naseem 1 BR', unit=f"1 BR {n1['type'].lower()}, {n1['view'].lower()}", unit_no=n1['unit'],
                 sqft=700, price=n1['price'], price_src='[D] IMKAN availability list', rent={'cons': 45_000, 'base': 55_000, 'opt': 65_000}),
 'naseem2': dict(NASEEM, name='Naseem AlJurf', short='Naseem 2 BR', unit=f"2 BR apartment, {n2['view'].lower()}", unit_no=n2['unit'],
                 sqft=1_281, price=n2['price'], price_src='[D] IMKAN availability list', rent={'cons': 65_000, 'base': 80_000, 'opt': 95_000}),
 'wilds1': dict(WILDS, name='The Wilds Residences', short='The Wilds 1 BR', unit='1 BR apartment', unit_no=w1['unit'], sqft=w1['sqft'], price=w1['price'],
                price_src='[Q] Aldar offer 9 Nov 2026; Aldar price book', rent={'cons': 60_000, 'base': 68_000, 'opt': 76_000},
                rent_src='[M] Majan 1 BR ≈ AED 60k average; 2026 contracts AED 57–75k (Property Finder, Bhomes)'),
 'wilds2': dict(WILDS, name='The Wilds Residences', short='The Wilds 2 BR', unit='2 BR apartment', unit_no=w2['unit'], sqft=w2['sqft'], price=w2['price'],
                price_src='[Q] Aldar offer 9 Nov 2026; Aldar price book', rent={'cons': 80_000, 'base': 90_000, 'opt': 100_000},
                rent_src='[M] Majan 2 BR ≈ AED 85k average; 2026 contracts AED 76–100k (Property Finder, Bhomes)'),
 'dt1_1': dict(SAM, name='SAMANA Downtown One', short='Downtown One 1 BR', unit=f"1 BR, {d1['view'].lower()}", unit_no=d1['unit'], sqft=d1['sqft'],
               price=d1['price'], price_src='[D] SAMANA availability 7 Dec 2026 (15% off list)', handover_m=35, sched=dt1_sched(), plan_src='[Q] SAMANA SO-563279 structure',
               rent={'cons': 50_000, 'base': 58_000, 'opt': 65_000}, rent_src='[M] Downtown Jebel Ali 1 BR: listings avg ≈ AED 60–65k; 2026 contracts AED 49–68k'),
 'dt1_2': dict(SAM, name='SAMANA Downtown One', short='Downtown One 2 BR', unit=f"2 BR, {d2['view'].lower()}", unit_no=d2['unit'], sqft=d2['sqft'],
               price=d2['price'], price_src='[D] SAMANA availability 7 Dec 2026 (15% off list)', handover_m=35, sched=dt1_sched(), plan_src='[Q] SAMANA SO-563279 structure',
               rent={'cons': 65_000, 'base': 72_000, 'opt': 80_000}, rent_src='[M] Suburbia 2 BR contracts 2026: AED 68,250–79,000'),
 'sh2_1': dict(SAM, name='SAMANA South Haven 2', short='South Haven 2 1 BR', unit=f"1 BR, {s1['view'].lower()}", unit_no=s1['unit'], sqft=s1['sqft'],
               price=s1['price'], price_src='[D] SAMANA availability 7 Dec 2026 (15% off list)', handover_m=32, sched=sh2_sched(), plan_src='[A] SAMANA standard 10/5/5 + 1% x 80',
               sc_psf=12, sc_src='[M] Dubai South ≈ AED 6–14/sq ft',
               rent={'cons': 45_000, 'base': 52_000, 'opt': 60_000}, rent_src='[M] Dubai South 1 BR ≈ AED 50k (Property Finder 12-month average); contracts AED 44–57k'),
}

def promo(key):
    w = M.P[key]; price = w['price']
    std = dict(dld=price * .04, admin=4_200, rebate=0.0); pr = dict(dld=0.0, admin=4_200, rebate=price * .02)
    for t in (std, pr):
        t['cash_today'] = price * .10 + t['dld'] + t['admin']; t['total_cost'] = price + t['dld'] + t['admin'] - t['rebate']
    return dict(price=price, standard=std, promo=pr, saving_confirmed=std['dld'], saving_conditional=pr['rebate'],
                saving_total=std['total_cost'] - pr['total_cost'], saving_pct=(std['total_cost'] - pr['total_cost']) / price)

if __name__ == '__main__':
    res = {k: M.analyse(k) for k in M.P}
    for k in res:
        res[k]['psf_known'] = not k.startswith('naseem')
    res['_promo'] = {k: promo(k) for k in ('wilds1', 'wilds2')}
    def stats(k, b):
        us = [u for u in AV[k] if u['beds'] == b]
        if not us: return None
        ps = [u['price'] for u in us]; f = [u['price'] / u['sqft'] for u in us if u.get('sqft')]
        return dict(n=len(us), min=min(ps), max=max(ps), psf_min=min(f) if f else None, psf_max=max(f) if f else None)
    res['_avail'] = {k: {b: stats(k, b) for b in (1, 2)} for k in AV}
    json.dump(res, open('results_units.json', 'w'), indent=1, default=str)
    for k in M.P:
        r = res[k]; b = r['scen']['base']
        print(f"{r['short']:20} {r['unit_no']:10} {r['price']:>10,.0f} today {r['cash_today']:>9,.0f} preH {r['before_handover']:>10,.0f} atH {r['at_handover']:>10,.0f} "
              f"postH {r['after_handover']:>9,.0f} gross {b['gross_yield']:.1%} net {b['net_yield']:.1%} cover {b['cover'] or 0:.0%} "
              f"irrA {[round((r['scen'][s]['exitA']['irr'] or 0)*100,1) for s in M.SCEN]} irrB {[round((r['scen'][s]['exitB']['irr'] or 0)*100,1) for s in M.SCEN]}")
    print(json.dumps(res['_avail'])); print({k: round(v['saving_total']) for k, v in res['_promo'].items()})
