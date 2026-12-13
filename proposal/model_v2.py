"""One consistent cash-flow model for the four selected projects (v2, Dec 2026).

Inputs come from developer documents where we have them, otherwise labelled estimates.
Booking date for every project: 15 Jan 2027. Run: python3 model_v2.py -> results_v2.json
"""
import json
from datetime import date

T0 = date(2027, 1, 15)
SELL_PCT, SELL_FIXED = 0.02, 5000          # agency fee + transfer/NOC allowance on exit
VACANCY, MGMT = 0.08, 0.05                 # share of gross rent
RENT_GROWTH = 0.02
GROWTH = {"cons": 0.00, "base": 0.04, "opt": 0.08}   # annual value growth, same bands for all


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return date(d.year + y, mo + 1, min(d.day, 28))


def yf(a, b):
    return (b - a).days / 365.25


def xirr(cfs):
    lo, hi = -0.99, 5.0
    f = lambda r: sum(v / (1 + r) ** yf(T0, d) for d, v in cfs)
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return round((lo + hi) / 2, 4)


# ---------- payment schedules (shares of price, must total 100%) ----------
def naseem_sched():   # IMKAN official 60:40 (10 signing / 50 construction / 40 completion)
    return [(T0, .10)] + [(add_months(T0, m), .125) for m in (2, 5, 8, 10)] + [(date(2027, 12, 15), .40)]

def wilds_sched():    # Aldar offer 09 Nov 2026: 10% booking, 40% instalments to Sep 2029, 50% handover Jun 2030
    q = [date(2027, 12, 15), date(2028, 3, 15), date(2028, 6, 15), date(2028, 9, 15),
         date(2028, 12, 15), date(2029, 3, 15), date(2029, 6, 15), date(2029, 9, 15)]
    return [(T0, .10)] + [(d, .05) for d in q] + [(date(2030, 6, 15), .50)]

def dt1_sched():      # Samana sales offer SO-563279: 10% DP, 1% x 70 months, +5% at months 6/12/18/24
    s = [(T0, .10)] + [(add_months(T0, m), .01) for m in range(1, 71)]
    s += [(add_months(T0, m), .05) for m in (6, 12, 18, 24)]
    return sorted(s)

def sh2_sched():      # typical Samana non-PDC plan (DT1 factbook): 15% DP, 5% m6, 5% m12, 1% x 75 months
    s = [(T0, .15), (add_months(T0, 6), .05), (add_months(T0, 12), .05)]
    s += [(add_months(T0, m), .01) for m in range(1, 76)]
    return sorted(s)


P = {
    "naseem": dict(name="Naseem AlJurf", unit="1BR", price=1_204_393, sqft=909, fee_pct=0.02, fee_fixed=0,
                   rebate=0, handover=date(2027, 12, 15), sched=naseem_sched(),
                   rent=(60_000, 72_000, 84_000), sc_psf=15,
                   status="price: listing; plan: IMKAN official 60:40; size inside official 807-1,141 sq ft range"),
    "wilds": dict(name="The Wilds Residences", unit="1BR", price=1_673_700, sqft=930, fee_pct=0.0, fee_fixed=4_200,
                  rebate=0.02, handover=date(2030, 6, 15), sched=wilds_sched(),
                  rent=(75_000, 85_000, 95_000), sc_psf=18,
                  status="Aldar sales offer 09 Nov 2026: price, size, plan, 4% DLD waiver, 2% rebate"),
    "dt1": dict(name="SAMANA Downtown One", unit="2BR (unit 1605)", price=1_549_000, sqft=943.67, fee_pct=0.04,
                fee_fixed=4_200, rebate=0, handover=date(2029, 12, 15), sched=dt1_sched(),
                rent=(85_000, 100_000, 115_000), sc_psf=16,
                status="Samana sales offer 11 Dec 2026 (after 15% discount); completion Dec 2029 per factbook"),
    "sh2": dict(name="SAMANA South Haven 2", unit="Studio", price=644_000, sqft=400, fee_pct=0.04, fee_fixed=4_200,
                rebate=0, handover=date(2029, 12, 15), sched=sh2_sched(),
                rent=(37_000, 42_000, 45_000), sc_psf=14,
                status="'from' price (Samana launch); plan = typical Samana plan; size and handover estimated"),
}


def analyse(k):
    p = P[k]
    pr = p["price"]
    assert abs(sum(s for _, s in p["sched"]) - 1) < 1e-9, k
    fees = pr * p["fee_pct"] + p["fee_fixed"]
    pays = [(d, pr * s) for d, s in p["sched"]]
    h = p["handover"]
    cash_today = sum(v for d, v in pays if d <= T0) + fees
    by_keys = sum(v for d, v in pays if d <= h) + fees
    after_keys = sum(v for d, v in pays if d > h)
    last = max(d for d, _ in pays)
    post_years = yf(h, last)
    annual_post = after_keys / post_years if post_years > 0 else 0
    rebate = pr * p["rebate"]
    out = dict(name=p["name"], unit=p["unit"], price=pr, sqft=p["sqft"], psf=round(pr / p["sqft"]),
               fees=round(fees), cash_today=round(cash_today), cash_by_keys=round(by_keys),
               pct_by_keys=round((by_keys - fees) / pr, 3), after_keys=round(after_keys),
               annual_after_keys=round(annual_post), last_payment=str(last), handover=str(h),
               rebate=round(rebate), total_cost=round(pr + fees - rebate), status=p["status"])
    sc = p["sc_psf"] * p["sqft"]
    out["service_charge"] = round(sc)
    scen = {}
    for i, (lab, g) in enumerate(GROWTH.items()):
        rent0 = p["rent"][i]
        net0 = rent0 * (1 - VACANCY - MGMT) - sc
        base_cfs = [(d, -v) for d, v in pays] + [(T0, -fees)] + ([(h, rebate)] if rebate else [])
        res = dict(rent=rent0, gross_yield=round(rent0 / pr, 4), net_rent=round(net0),
                   net_yield=round(net0 / (pr + fees), 4))
        if after_keys:
            res["rent_cover_gross"] = round(rent0 / annual_post, 3)
            res["rent_cover_net"] = round(net0 / annual_post, 3)
        # B: sell at handover (buyer assumes nothing; we settle all outstanding at sale)
        v_h = pr * (1 + g) ** yf(T0, h)
        cfs = base_cfs.copy()
        paid_pre = [(d, v) for d, v in cfs if d <= h]
        outstanding = after_keys
        proceeds = v_h * (1 - SELL_PCT) - SELL_FIXED - outstanding
        cfsB = paid_pre + [(h, proceeds)]
        invB = -sum(v for _, v in paid_pre if v < 0)
        res["B_profit"] = round(sum(v for _, v in cfsB))
        res["B_roic"] = round(res["B_profit"] / invB, 4)
        # C / D: rent from handover, hold 5 / 10 years, then sell
        for tag, yrs in (("C", 5), ("D", 10)):
            cf = base_cfs.copy()
            for y in range(yrs):
                cf.append((add_months(h, 12 * y + 12), (rent0 * (1 + RENT_GROWTH) ** y) * (1 - VACANCY - MGMT) - sc))
            exit_d = add_months(h, 12 * yrs)
            v = pr * (1 + g) ** yf(T0, exit_d)
            unpaid = sum(val for d, val in pays if d > exit_d)
            cf.append((exit_d, v * (1 - SELL_PCT) - SELL_FIXED - unpaid))
            cf = [(d, val) for d, val in cf if not (d > exit_d and val < 0)]
            inv = -sum(val for _, val in cf if val < 0)
            res[f"{tag}_profit"] = round(sum(val for _, val in cf))
            res[f"{tag}_irr"] = xirr(cf)
            res[f"{tag}_roic"] = round(res[f"{tag}_profit"] / inv, 4)
        scen[lab] = res
    # break-even value change at handover (sale covers price + fees + selling costs - rebate)
    be = (pr + fees - rebate + SELL_FIXED) / (1 - SELL_PCT)
    out["breakeven_at_keys"] = round(be / pr - 1, 4)
    out["scen"] = scen
    return out


if __name__ == "__main__":
    R = {k: analyse(k) for k in P}
    R["_meta"] = dict(booking=str(T0), growth=GROWTH, vacancy=VACANCY, mgmt=MGMT, rent_growth=RENT_GROWTH,
                      sell_pct=SELL_PCT, sell_fixed=SELL_FIXED)
    json.dump(R, open("results_v2.json", "w"), indent=1)
    for k in P:
        r = R[k]; b = r["scen"]["base"]
        print(f"{k:7} price {r['price']:>9,} psf {r['psf']:>5} today {r['cash_today']:>8,} bykeys {r['cash_by_keys']:>9,} "
              f"({r['pct_by_keys']:.0%}) after {r['after_keys']:>8,} /yr {r['annual_after_keys']:>7,} BE {r['breakeven_at_keys']:.1%}")
        for s in ("cons", "base", "opt"):
            x = r["scen"][s]
            print(f"     {s:4} gy {x['gross_yield']:.1%} ny {x['net_yield']:.1%} B {x['B_profit']:>9,} ({x['B_roic']:.1%}) "
                  f"C irr {x['C_irr']} prof {x['C_profit']:>9,}  D irr {x['D_irr']}  cover {x.get('rent_cover_gross','-')}/{x.get('rent_cover_net','-')}")
