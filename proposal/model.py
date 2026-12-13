"""Aura Home — four-project financial model (indicative).
Every input is listed in ASSUMPTIONS with its status. Replace with the client's
official quotations before any decision. Run: python3 proposal/model.py
"""
import json
from datetime import date

T0 = date(2027, 1, 15)          # assumed booking date
DISC = 0.06                     # discount rate for NPV (opportunity cost, disclosed)

def yf(d):  # year fraction from T0
    return (d - T0).days / 365.25

def months_after(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return date(d.year + y, mo + 1, min(d.day, 28))

P = {}
# ---------- 1. Naseem AlJurf (IMKAN) — 1BR apartment ----------
P["naseem"] = dict(
    name="Naseem AlJurf — 1BR apartment", emirate="AD", price=1_204_393, size=909,
    fees_pct=0.02, fees_fixed=0,     # ADREC registration 2% (conservative: may be 1% buyer share)
    handover=date(2027, 12, 15),
    sched=[(T0, .10), (date(2027,3,15), .125), (date(2027,6,15), .125),
           (date(2027,9,15), .125), (date(2027,11,15), .125), (date(2027,12,15), .40)],
    rent=None, sc_psf=15)
# ---------- 2. The Wilds Residences (Aldar x Dubai Holding) — 1BR ----------
wilds_constr = [(date(2027,7,15), .11), (date(2028,1,15), .11), (date(2028,7,15), .11),
                (date(2029,1,15), .11), (date(2029,4,15), .11)]
P["wilds_std"] = dict(
    name="The Wilds Residences — 1BR (standard 10/55/35)", emirate="DXB", price=1_600_000, size=800,
    fees_pct=0.04, fees_fixed=4_200, handover=date(2029,6,15),
    sched=[(T0, .10)] + wilds_constr + [(date(2029,6,15), .35)], rent=None, sc_psf=18)
P["wilds"] = dict(P["wilds_std"], name="The Wilds Residences — 1BR (promo: 5% down + 4% DLD waived)",
    fees_pct=0.0, sched=[(T0, .05), (date(2027,7,15), .05)] + wilds_constr + [(date(2029,6,15), .35)])
# ---------- 3. SAMANA Dubai South Project 1 (candidate: Samana Hills South 3) ----------
s1 = [(T0, .15), (months_after(T0, 12), .10)] + [(months_after(T0, 12 + k), .01) for k in range(1, 76)]
P["samana1"] = dict(
    name="SAMANA Project 1 (cand. Samana Hills South 3) — 1BR, PDC plan", emirate="DXB",
    price=998_889, size=700, fees_pct=0.04, fees_fixed=4_200, handover=date(2028,12,15),
    sched=s1, rent=(50_000, 57_000, 62_000), sc_psf=14)
# ---------- 4. SAMANA Dubai South Project 2 (candidate: Samana South Haven) ----------
P["samana2"] = dict(
    name="SAMANA Project 2 (cand. Samana South Haven) — studio, 10/15/75", emirate="DXB",
    price=630_000, size=450, fees_pct=0.04, fees_fixed=4_200, handover=date(2029,6,15),
    sched=[(T0, .10), (date(2028,1,15), .05), (date(2028,7,15), .05), (date(2029,1,15), .05),
           (date(2029,6,15), .75)], rent=(37_000, 42_000, 45_000), sc_psf=14)

YIELD_ASSUMED = (0.045, 0.055, 0.065)   # gross yield bands where no rental evidence exists
APPREC_HANDOVER = (-0.10, 0.0, 0.15)    # what-if change in value by handover (not a forecast)
APPREC_5Y = (-0.10, 0.10, 0.25)         # what-if total change, handover + 5 years
SELL_COST = 0.02; SELL_FIXED = 5_000
OPEX = 0.08 + 0.05                       # vacancy 8% + management 5% of rent
SCEN = ("Conservative", "Base", "Optimistic")

def xirr(cfs):
    lo, hi = -0.99, 5.0
    f = lambda r: sum(c / (1 + r) ** yf(d) for d, c in cfs)
    if f(lo) * f(hi) > 0: return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0: hi = mid
        else: lo = mid
    return mid

def npv(cfs, r=DISC):
    return sum(c / (1 + r) ** yf(d) for d, c in cfs)

out = {}
for k, p in P.items():
    pr = p["price"]; assert abs(sum(s for _, s in p["sched"]) - 1) < 1e-9, k
    fees = pr * p["fees_pct"] + p["fees_fixed"]
    pay = [(d, pr * s) for d, s in p["sched"]]
    ho = p["handover"]; m12 = months_after(T0, 12)
    today = sum(a for d, a in pay if d == T0) + fees
    first12 = sum(a for d, a in pay if d <= m12) + fees
    pre_ho = sum(a for d, a in pay if d < ho) + fees
    at_ho = sum(a for d, a in pay if d == ho)
    post_ho = sum(a for d, a in pay if d > ho)
    paid_by_ho = pre_ho + at_ho
    outstanding_ho = post_ho
    sc = p["sc_psf"] * p["size"]
    rents = p["rent"] or tuple(round(pr * y) for y in YIELD_ASSUMED)
    r = dict(name=p["name"], price=pr, size=p["size"], psf=round(pr / p["size"]),
             fees=round(fees), cash_today=round(today), first12=round(first12),
             pre_handover=round(pre_ho), at_handover=round(at_ho), post_handover=round(post_ho),
             cash_by_handover=round(paid_by_ho), handover=ho.isoformat(),
             last_payment=max(d for d, _ in pay).isoformat(),
             total_cost=round(pr + fees), service_charge=round(sc),
             rent_evidence=p["rent"] is not None, scen={})
    # break-even resale at handover: proceeds after costs = cash invested + outstanding balance
    r["breakeven_resale"] = round((paid_by_ho + outstanding_ho + SELL_FIXED) / (1 - SELL_COST))
    r["breakeven_vs_price"] = round(r["breakeven_resale"] / pr - 1, 4)
    for i, s in enumerate(SCEN):
        # A) resale at handover
        v = pr * (1 + APPREC_HANDOVER[i])
        net = v * (1 - SELL_COST) - SELL_FIXED - outstanding_ho
        profit = net - paid_by_ho
        cfs = [(T0, -fees)] + [(d, -a) for d, a in pay if d <= ho] + [(ho, net)]
        # B) rental hold 5 years after handover, then sell
        rent = rents[i]; noi = rent * (1 - OPEX) - sc
        end = date(ho.year + 5, ho.month, ho.day)
        cfs_h = [(T0, -fees)] + [(d, -a) for d, a in pay]
        cfs_h += [(date(ho.year + y, ho.month, ho.day), noi) for y in range(1, 6)]
        v5 = pr * (1 + APPREC_5Y[i]); cfs_h.append((end, v5 * (1 - SELL_COST) - SELL_FIXED))
        tot_in = fees + pr; prof_h = sum(c for _, c in cfs_h)
        r["scen"][s] = dict(
            value_at_handover=round(v), net_proceeds_handover=round(net),
            profit_handover=round(profit), roic_handover=round(profit / paid_by_ho, 4),
            irr_handover=None if xirr(cfs) is None else round(xirr(cfs), 4),
            rent=round(rent), gross_yield=round(rent / pr, 4), net_rent=round(noi),
            net_yield_on_cost=round(noi / tot_in, 4),
            hold5_profit=round(prof_h), hold5_roic=round(prof_h / tot_in, 4),
            hold5_irr=None if xirr(cfs_h) is None else round(xirr(cfs_h), 4))
    out[k] = r

# The Wilds promotion: value of the waiver vs the deferral, standard vs promo
std = [(T0, -P["wilds_std"]["price"] * P["wilds_std"]["fees_pct"] - 4200)] + \
      [(d, -1_600_000 * s) for d, s in P["wilds_std"]["sched"]]
pro = [(T0, -4200)] + [(d, -1_600_000 * s) for d, s in P["wilds"]["sched"]]
out["wilds_promo"] = dict(
    dld_waiver_cash=64_000, deferral_amount=80_000, deferral_months=6,
    npv_std=round(npv(std)), npv_promo=round(npv(pro)),
    npv_benefit=round(npv(pro) - npv(std)),
    deferral_only_npv=round(npv(pro) - npv(std) - 64_000),
    cash_today_std=out["wilds_std"]["cash_today"], cash_today_promo=out["wilds"]["cash_today"],
    discount_rate=DISC)
json.dump(out, open(__file__.replace("model.py", "results.json"), "w"), indent=1)
for k in ["naseem", "wilds", "wilds_std", "samana1", "samana2"]:
    r = out[k]
    print(f"\n{r['name']}\n price {r['price']:,} psf {r['psf']} fees {r['fees']:,} today {r['cash_today']:,} "
          f"12m {r['first12']:,} preHO {r['pre_handover']:,} atHO {r['at_handover']:,} postHO {r['post_handover']:,} "
          f"byHO {r['cash_by_handover']:,} BE {r['breakeven_resale']:,} ({r['breakeven_vs_price']:+.1%}) last {r['last_payment']} SC {r['service_charge']:,}")
    for s, x in r["scen"].items():
        print(f"  {s:12s} HO-exit profit {x['profit_handover']:>10,} ROIC {x['roic_handover']:+.1%} IRR {x['irr_handover']} | "
              f"rent {x['rent']:,} gy {x['gross_yield']:.1%} ny {x['net_yield_on_cost']:.1%} | hold5 profit {x['hold5_profit']:,} ROIC {x['hold5_roic']:+.1%} IRR {x['hold5_irr']}")
print("\nWilds promo:", out["wilds_promo"])
