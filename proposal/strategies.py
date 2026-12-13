"""Best investment formula per project: compares four exits on the same dated cash flows.
  A) assignment (resale before handover, once >=40% paid and developer NOC)  B) resale at handover
  C) rent 5 years after handover, then sell   D) rent 10 years after handover, then sell
Growth bands are anchored to 2026 evidence but heavily haircut (see GROWTH). Not forecasts."""
import json
from datetime import date
from model import P, T0, xirr, yf, months_after

# annual value growth (conservative, base, optimistic), haircut from 2026 evidence:
# Abu Dhabi apartments +16% to +24% YoY 2026 (ValuStrat, Cavendish Maxwell); Dubai South resale +12% to +19% (2026);
# Dubailand: no area series found -> Dubai-wide bands.
GROWTH = {"naseem": (0.0, 0.05, 0.10), "wilds": (0.0, 0.04, 0.08), "samana1": (0.0, 0.05, 0.10), "samana2": (0.0, 0.05, 0.10)}
# year-1 gross rent (cons, base, opt), AED
RENT = {"naseem": (60_000, 72_000, 84_000),   # AD apartment avg yield ~6.6% (Reliant, Mar 2026) -> 5-7% on 1.2M
        "wilds": (75_000, 85_000, 95_000),    # Majan 1BR asking 70-80k; premium for Aldar product
        "samana1": (50_000, 57_000, 62_000),  # Dubai South 1BR avg 57k (H1 2026)
        "samana2": (37_000, 42_000, 45_000)}  # Dubai South studio avg 42k (H1 2026)
RENT_GROWTH = 0.02; OPEX = 0.13; SELL = 0.02; SELL_FIX = 5_000; NOC = 5_000; THRESH = 0.40
NAMES = {"naseem": "Naseem AlJurf", "wilds": "The Wilds (promo)", "samana1": "SAMANA P1", "samana2": "SAMANA P2"}

def run(k, i):
    p = P[k]; pr = p["price"]; fees = pr * p["fees_pct"] + p["fees_fixed"]; g = GROWTH[k][i]
    pay = sorted((d, pr * s) for d, s in p["sched"]); ho = p["handover"]
    val = lambda d: pr * (1 + g) ** yf(d)
    res = {}
    # A) assignment: first instalment date after which cumulative paid >= 40%, strictly before handover
    cum = 0; when = None
    for d, a in pay:
        cum += a
        if cum / pr >= THRESH - 1e-9 and d < ho: when = d; break
    if when:
        paid = sum(a for d, a in pay if d <= when)
        net = val(when) - pr + paid - SELL * pr - NOC - SELL_FIX   # buyer refunds paid amount + premium
        cfs = [(T0, -fees)] + [(d, -a) for d, a in pay if d <= when] + [(when, net)]
        inv = paid + fees; res["A"] = dict(exit=when.isoformat(), invested=inv, profit=net - paid, roic=(net - paid - fees) / inv, irr=xirr(cfs))
        res["A"]["profit"] = net - paid - fees
    # B) resale at handover (buyer settles any post-handover balance)
    owed = sum(a for d, a in pay if d > ho); paid = sum(a for d, a in pay if d <= ho)
    net = val(ho) * (1 - SELL) - SELL_FIX - owed
    cfs = [(T0, -fees)] + [(d, -a) for d, a in pay if d <= ho] + [(ho, net)]
    res["B"] = dict(exit=ho.isoformat(), invested=paid + fees, profit=net - paid - fees, roic=(net - paid - fees) / (paid + fees), irr=xirr(cfs))
    # C/D) rent N years then sell
    sc = p["sc_psf"] * p["size"]
    for key, n in (("C", 5), ("D", 10)):
        end = date(ho.year + n, ho.month, ho.day)
        cfs = [(T0, -fees)] + [(d, -a) for d, a in pay]
        rents = []
        for y in range(1, n + 1):
            r = RENT[k][i] * (1 + RENT_GROWTH) ** (y - 1); noi = r * (1 - OPEX) - sc * (1.02 ** (y - 1))
            rents.append(noi); cfs.append((date(ho.year + y, ho.month, ho.day), noi))
        cfs.append((end, val(end) * (1 - SELL) - SELL_FIX))
        inv = pr + fees; prof = sum(c for _, c in cfs)
        res[key] = dict(exit=end.isoformat(), invested=inv, profit=prof, roic=prof / inv, irr=xirr(cfs),
                        gross_yield=RENT[k][i] / pr, net_yield=rents[0] / inv, cash_on_cash_y1=rents[0] / inv)
    return res

out = {}
for k in GROWTH:
    out[k] = {s: run(k, i) for i, s in enumerate(("cons", "base", "opt"))}
json.dump(out, open("proposal/strategies.json", "w"), indent=1, default=str)
L = {"A": "Assign pre-HO", "B": "Sell at HO", "C": "Rent 5y+sell", "D": "Rent 10y+sell"}
for k, v in out.items():
    print(f"\n== {NAMES[k]}  growth {GROWTH[k]}  rent {RENT[k]}")
    for s in v["base"]:
        row = " | ".join(f"{sc}: ROIC {v[sc][s]['roic']:+.0%} IRR {v[sc][s]['irr']*100 if v[sc][s]['irr'] is not None else float('nan'):5.1f}% P {v[sc][s]['profit']/1e3:,.0f}k" for sc in ("cons", "base", "opt"))
        print(f" {L[s]:14s} exit {v['base'][s]['exit']} inv {v['base'][s]['invested']/1e3:,.0f}k || {row}")
    print(f"  gross yield base {v['base']['C']['gross_yield']:.1%}  net yield y1 {v['base']['C']['net_yield']:.1%}")
