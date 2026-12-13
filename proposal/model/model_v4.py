"""UAE investment proposal, financial model v4 (Dec 2026).

One model for the four projects. Every input carries a source tag:
  [Q]  official quotation or developer sales offer
  [D]  developer document (brochure, factbook, website, promotions sheet)
  [L]  listing or broker asking price (not a transaction)
  [M]  market evidence (transactions or published market reports)
  [A]  assumption made for this model; replace with a quotation or evidence

Run:  python3 model_v4.py   ->  results_v4.json
The Excel workbook (build_xlsx.py) re-implements the same logic with live formulas;
verify_xlsx.py recalculates it in LibreOffice and checks it against this file.
"""
import json
from datetime import date

T0 = date(2027, 1, 15)                       # [A] assumed booking date for every project
SELL_PCT, SELL_FIXED = 0.02, 5_000           # [A] agency 2% + transfer/NOC allowance on exit
OPEX_PCT = 0.15                              # [A] vacancy 8% + management 5% + upkeep 2% of gross rent
RENT_GROWTH = 0.02                           # [A] a year, all scenarios
LEASE_UP_MONTHS = 3                          # [A] first rent 3 months after handover
HOLD_YEARS = 5                               # [A] hold period after handover for exit B
GROWTH = {"cons": 0.00, "base": 0.03, "opt": 0.06}   # [A] annual value growth from purchase price
SCEN = ("cons", "base", "opt")


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return date(d.year + y, mo + 1, d.day)


def month_index(d):
    return (d.year - T0.year) * 12 + d.month - T0.month


def yf(a, b):
    return (b - a).days / 365.25


def xirr(flows):
    """Annualised IRR of dated cash flows (bisection, Excel XIRR convention)."""
    f = lambda r: sum(v / (1 + r) ** yf(T0, d) for d, v in flows)
    lo, hi = -0.95, 3.0
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(300):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- schedules
# Each schedule is a list of (month offset from booking, share of price).
def naseem_sched():
    # [D] IMKAN website 40:60 plan: 10% on signing, 30% construction, 60% on completion.
    # [A] construction 30% as six 5% instalments every 3 months; completion Aug 2028 (advisor: Q2-Q3 2028).
    return [(0, .10)] + [(m, .05) for m in (3, 6, 9, 12, 15, 18)] + [(19, .60)]


def wilds_sched():
    # [D/Q] Aldar sales offer 09 Nov 2026: 10% booking, 40% instalments to Sep 2029, 50% on handover Jun 2030.
    # [A] the 40% split into eight quarterly 5% instalments, Dec 2027 to Sep 2029.
    return [(0, .10)] + [(m, .05) for m in (11, 14, 17, 20, 23, 26, 29, 32)] + [(41, .50)]


def dt1_sched():
    # [Q] SAMANA sales offer SO-563279 (11 Dec 2026): 10% down, 1% a month for 70 months,
    #     plus 5% at months 6, 12, 18 and 24.
    s = [(0, .10)] + [(m, .01) for m in range(1, 71)] + [(m, .05) for m in (6, 12, 18, 24)]
    return sorted(s)


def sh2_sched():
    # [A] no SAMANA quotation for South Haven 2. Uses SAMANA's published post-dated-cheque structure
    #     (Downtown One factbook): 10% down, 5% at month 6, 5% at month 12, 1% a month for 80 months.
    s = [(0, .10), (6, .05), (12, .05)] + [(m, .01) for m in range(1, 81)]
    return sorted(s)


P = {
    "naseem": dict(
        name="Naseem AlJurf", short="Naseem", developer="IMKAN", emirate="Abu Dhabi",
        unit="3 BR apartment, West Block (type to confirm)", unit_no="Not selected",
        sqft=2024, price=3_117_000, price_src="[L] Bayut listing, initial sale, Dec 2026",
        fee_pct=0.02, fee_fixed=0, fee_note="[A] Abu Dhabi registration 2%, assumed paid in full by buyer at signing",
        rebate_pct=0.0, handover_m=19, sched=naseem_sched(),
        sc_psf=15, sc_src="[A] no published service-charge figure for Naseem",
        rent={"cons": 100_000, "base": 120_000, "opt": 140_000},
        rent_src="[A] no rental evidence found for AlJurf apartments; test with local leasing agents",
        plan_src="[D] IMKAN 40:60 plan; [A] instalment dates",
    ),
    "wilds": dict(
        name="The Wilds Residences", short="The Wilds", developer="Aldar × Dubai Holding", emirate="Dubai",
        unit="3 BR apartment with maid's room", unit_no="Quoted by Aldar (number not on sheet)",
        sqft=round(186.61 * 10.7639, 1), price=3_189_804, price_src="[Q] Aldar sales offer 09 Nov 2026 (promotions sheet)",
        fee_pct=0.0, fee_fixed=4_200, fee_note="[D] 4% DLD fee waived (Aldar offer); [A] AED 4,200 admin still payable",
        rebate_pct=0.02, handover_m=41, sched=wilds_sched(),
        sc_psf=18, sc_src="[A] premium amenity community; no published rate yet",
        rent={"cons": 115_000, "base": 130_000, "opt": 145_000},
        rent_src="[M] Majan 3 BR apartments: avg rent AED 130,000 (Property Finder), listings AED 130-145k; "
                 "The Wilds units are larger and newer",
        plan_src="[Q] Aldar offer; [A] instalment dates",
    ),
    "dt1": dict(
        name="SAMANA Downtown One", short="Downtown One", developer="SAMANA", emirate="Dubai",
        unit="2 BR apartment, unit 1605 (16th floor)", unit_no="1605",
        sqft=943.67, price=1_549_000, price_src="[Q] SAMANA sales offer SO-563279, 11 Dec 2026 (15% off AED 1,822,353)",
        fee_pct=0.04, fee_fixed=4_200, fee_note="[Q] DLD 4% + AED 4,200 admin, due at booking",
        rebate_pct=0.0, handover_m=35, sched=dt1_sched(),
        sc_psf=15, sc_src="[A] Dubai apartments typically AED 10-30/sq ft; building rate not yet published",
        rent={"cons": 65_000, "base": 72_000, "opt": 80_000},
        rent_src="[M] Downtown Jebel Ali 2 BR rental contracts 2026: AED 68,250 (970 and 1,026 sq ft) and "
                 "AED 79,000 (1,207 sq ft), Suburbia (Property Finder transactions)",
        plan_src="[Q] SAMANA offer SO-563279",
    ),
    "sh2": dict(
        name="SAMANA South Haven 2", short="South Haven 2", developer="SAMANA", emirate="Dubai",
        unit="2 BR + store (illustrative)", unit_no="Not selected (brochure types 204-604)",
        sqft=1079, price=1_340_000, price_src="[L] broker asking prices, Oct 2026 (no SAMANA quotation)",
        fee_pct=0.04, fee_fixed=4_200, fee_note="[D] DLD 4% + [A] AED 4,200 admin, due at booking",
        rebate_pct=0.0, handover_m=35, sched=sh2_sched(),
        sc_psf=12, sc_src="[M] Dubai South among cheapest areas, about AED 6-14/sq ft",
        rent={"cons": 62_000, "base": 70_000, "opt": 78_000},
        rent_src="[M] Dubai South average annual rent AED 82,063, all homes, Jan-Aug 2026 (Anarock); "
                 "Emaar South apartments about AED 69/sq ft a year (Bayut)",
        plan_src="[A] SAMANA standard 80-month structure; completion [A] Dec 2029",
    ),
}


def analyse(key):
    p = P[key]
    price, H = p["price"], p["handover_m"]
    hdate = add_months(T0, H)
    fees = round(price * p["fee_pct"] + p["fee_fixed"], 2)
    rebate = round(price * p["rebate_pct"], 2)
    pays = [(m, round(price * s, 2)) for m, s in p["sched"]]
    assert abs(sum(s for _, s in p["sched"]) - 1) < 1e-9, key

    paid = lambda cond: sum(a for m, a in pays if cond(m))
    cash_today = paid(lambda m: m == 0) + fees
    first12 = paid(lambda m: m <= 12) + fees
    before_h = paid(lambda m: m < H) + fees
    at_h = paid(lambda m: m == H)
    after_h = paid(lambda m: m > H)
    last_m = max(m for m, _ in pays)
    total_cost = price + fees - rebate
    sc = p["sc_psf"] * p["sqft"]

    # break-even resale value at handover (recover total acquisition cost after selling costs)
    be = (total_cost + SELL_FIXED) / (1 - SELL_PCT)

    # Aldar-style instalment load after handover, first full rent year (months H+3 .. H+14)
    yr = range(H + LEASE_UP_MONTHS, H + LEASE_UP_MONTHS + 12)
    inst_yr1 = paid(lambda m: m in yr)

    out = dict(
        key=key, name=p["name"], short=p["short"], developer=p["developer"], unit=p["unit"], unit_no=p["unit_no"],
        sqft=p["sqft"], price=price, psf=price / p["sqft"], fees=fees, rebate=rebate, total_cost=total_cost,
        handover=hdate.isoformat(), last_payment=add_months(T0, last_m).isoformat(),
        cash_today=cash_today, first12=first12, before_handover=before_h, at_handover=at_h,
        after_handover=after_h, after_handover_years=(last_m - H) / 12,
        service_charge=sc, breakeven_value=be, breakeven_pct=be / price - 1,
        golden_visa_value_test=price >= 2_000_000,
        sources=dict(price=p["price_src"], fees=p["fee_note"], plan=p["plan_src"], rent=p["rent_src"], sc=p["sc_src"]),
        schedule=[(add_months(T0, m).isoformat(), s, round(price * s, 2)) for m, s in p["sched"]],
        scen={},
    )

    for s in SCEN:
        g, rent0 = GROWTH[s], p["rent"][s]
        net0 = rent0 * (1 - OPEX_PCT) - sc
        # ---- dated monthly flows (investor view: negative = cash out)
        flows = {}
        def add(m, v):
            flows[m] = flows.get(m, 0) + v
        add(0, -fees)
        for m, a in pays:
            add(m, -a)
        add(H, rebate)
        # exit A: sell at handover; buyer settles any balance still owed to the developer
        vA = price * (1 + g) ** (H / 12)
        fA = {m: v for m, v in flows.items() if m <= H}
        fA[H] = fA.get(H, 0) - after_h + vA * (1 - SELL_PCT) - SELL_FIXED
        # exit B: hold HOLD_YEARS after handover, rent from H+3, then sell
        end = H + 12 * HOLD_YEARS
        fB = dict(flows)
        for m in range(H + LEASE_UP_MONTHS, end + 1):
            k = (m - H - LEASE_UP_MONTHS) // 12
            fB[m] = fB.get(m, 0) + (rent0 * (1 + RENT_GROWTH) ** k * (1 - OPEX_PCT) - sc) / 12
        vB = price * (1 + g) ** (end / 12)
        fB[end] = fB.get(end, 0) + vB * (1 - SELL_PCT) - SELL_FIXED

        def summary(fl):
            dated = [(add_months(T0, m), v) for m, v in sorted(fl.items())]
            outlay = -sum(v for v in fl.values() if v < 0)
            profit = sum(fl.values())
            return dict(profit=profit, cash_in=outlay, roic=profit / outlay, irr=xirr(dated))

        # rent coverage of instalments in the first full rent year after handover
        net_yr1 = net0
        cover = (net_yr1 / inst_yr1) if inst_yr1 else None
        out["scen"][s] = dict(
            growth=g, rent=rent0, gross_yield=rent0 / price, net_rent=net0, net_yield=net0 / total_cost,
            value_at_handover=vA, value_at_exit=vB, exitA=summary(fA), exitB=summary(fB),
            inst_yr1=inst_yr1, cover=cover, shortfall_yr1=max(inst_yr1 - net_yr1, 0) if inst_yr1 else 0,
        )
    return out


def wilds_promo():
    """Same unit, same price: standard Dubai terms vs the Aldar offer of 09 Nov 2026."""
    w = P["wilds"]
    price, sc = w["price"], w["sc_psf"] * w["sqft"]
    booking = price * 0.10
    std = dict(dld=price * 0.04, admin=4_200, rebate=0.0)
    promo = dict(dld=0.0, admin=4_200, rebate=price * 0.02)
    for t in (std, promo):
        t["cash_today"] = booking + t["dld"] + t["admin"]
        t["total_cost"] = price + t["dld"] + t["admin"] - t["rebate"]
    return dict(
        price=price, booking=booking, standard=std, promo=promo,
        saving_confirmed=std["dld"] - promo["dld"],          # waived at booking once the SPA is signed
        saving_conditional=promo["rebate"],                  # paid back at handover, Jun 2030
        amc_waiver_est=sc,                                   # 1-year AMC waiver, valued at 1 year of est. service charge [A]
        saving_total=std["total_cost"] - promo["total_cost"],
        saving_pct=(std["total_cost"] - promo["total_cost"]) / price,
    )


if __name__ == "__main__":
    import os
    res = {k: analyse(k) for k in P}
    res["_promo"] = wilds_promo()
    res["_assumptions"] = dict(
        booking_date=T0.isoformat(), selling_costs=f"{SELL_PCT:.0%} + AED {SELL_FIXED:,}",
        opex_pct_of_rent=OPEX_PCT, rent_growth=RENT_GROWTH, lease_up_months=LEASE_UP_MONTHS,
        hold_years_after_handover=HOLD_YEARS, growth=GROWTH,
    )
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_v4.json")
    json.dump(res, open(path, "w"), indent=1, default=str)
    for k in P:
        r = res[k]
        print(f"{r['short']:14} price {r['price']:>11,.0f} psf {r['psf']:>6,.0f} today {r['cash_today']:>10,.0f} "
              f"12m {r['first12']:>11,.0f} preH {r['before_handover']:>11,.0f} atH {r['at_handover']:>11,.0f} "
              f"postH {r['after_handover']:>10,.0f} BE {r['breakeven_pct']:+.1%}")
        for s in SCEN:
            x = r["scen"][s]
            cov = f" cover {x['cover']:.0%} short {x['shortfall_yr1']:,.0f}" if x["cover"] else ""
            print(f"   {s:4} gross {x['gross_yield']:.1%} net {x['net_yield']:.1%} | A irr "
                  f"{(x['exitA']['irr'] or 0):+.1%} roic {x['exitA']['roic']:+.1%} | B irr {(x['exitB']['irr'] or 0):+.1%} "
                  f"roic {x['exitB']['roic']:+.1%} profit {x['exitB']['profit']:,.0f}{cov}")
    print(json.dumps(res["_promo"], indent=1))
