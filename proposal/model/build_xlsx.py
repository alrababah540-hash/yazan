"""Builds Financial_Model_v4.xlsx with live formulas from the inputs in model_v4.py."""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
import model_v4 as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Financial_Model_v4.xlsx")
KEYS = list(M.P)
SC = M.SCEN
BLUE = Font(color="1F4E9C")            # inputs
BOLD = Font(bold=True)
HEAD = PatternFill("solid", fgColor="0D4C57")
HF = Font(bold=True, color="FFFFFF")
INP = PatternFill("solid", fgColor="EEF4FB")
thin = Border(bottom=Side(style="thin", color="D0D0D0"))
AED = '#,##0;[Red]-#,##0'
PCT = '0.0%'

wb = Workbook()

# ---------------------------------------------------------------- README
ws = wb.active
ws.title = "README"
lines = [
    "UAE Investment Proposal — Financial Model v4 (December 2026)",
    "",
    "Indicative analysis prepared by Expora Realty. Not an offer and not a guarantee of any return.",
    "Blue cells on 'Inputs' are inputs. Every other figure is a formula.",
    "",
    "Source tags used in the Inputs sheet:",
    "[Q] official quotation or developer sales offer",
    "[D] developer document (brochure, factbook, website, promotions sheet)",
    "[L] listing or broker asking price, not a transaction",
    "[M] market evidence: transactions or published market reports",
    "[A] assumption for this model; replace with a quotation or evidence",
    "",
    "Sheets: Inputs · Schedules (payment plans) · Summary (capital required) · Cashflows (monthly, 3 scenarios x 2 exits)",
    "        Returns (profit, ROIC, XIRR) · Coverage (SAMANA rent vs instalments) · Aldar promotion · Market evidence",
    "",
    "Exit A: sell at handover; any balance still owed to the developer is settled from the sale.",
    "Exit B: hold for 5 years after handover, rent from 3 months after handover, then sell.",
    "Annualised returns (XIRR) use the dated monthly cash flows on 'Cashflows'.",
]
for i, t in enumerate(lines, 1):
    ws.cell(i, 1, t).font = Font(bold=(i == 1), size=14 if i == 1 else 11)
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- Inputs
wi = wb.create_sheet("Inputs")
wi["A1"], wi["A1"].font = "Inputs", Font(bold=True, size=14)
wi.cell(3, 1, "Input").font = HF
for j, k in enumerate(KEYS):
    c = wi.cell(3, 2 + j, M.P[k]["short"]); c.font = HF; c.fill = HEAD
wi.cell(3, 1).fill = HEAD
wi.cell(3, 6, "Source / note").font = HF; wi.cell(3, 6).fill = HEAD

rows = [
    ("unit", "Unit", lambda p: p["unit"], None),
    ("unit_no", "Unit number", lambda p: p["unit_no"], None),
    ("price", "Price (AED)", lambda p: p["price"], AED),
    ("sqft", "Area (sq ft)", lambda p: p["sqft"], '#,##0.0'),
    ("fee_pct", "Registration fee (% of price)", lambda p: p["fee_pct"], PCT),
    ("fee_fixed", "Fixed admin fee (AED)", lambda p: p["fee_fixed"], AED),
    ("rebate_pct", "Rebate at handover (% of price)", lambda p: p["rebate_pct"], PCT),
    ("H", "Handover (months after booking)", lambda p: p["handover_m"], '0'),
    ("sc_psf", "Service charge (AED / sq ft / yr)", lambda p: p["sc_psf"], '0.0'),
    ("rent_cons", "Annual rent, conservative", lambda p: p["rent"]["cons"], AED),
    ("rent_base", "Annual rent, base", lambda p: p["rent"]["base"], AED),
    ("rent_opt", "Annual rent, optimistic", lambda p: p["rent"]["opt"], AED),
]
notes = {
    "price": lambda p: p["price_src"], "fee_pct": lambda p: p["fee_note"], "H": lambda p: p["plan_src"],
    "sc_psf": lambda p: p["sc_src"], "rent_base": lambda p: p["rent_src"],
}
R = {}
for i, (key, label, f, fmt) in enumerate(rows):
    r = 4 + i
    R[key] = r
    wi.cell(r, 1, label)
    for j, k in enumerate(KEYS):
        c = wi.cell(r, 2 + j, f(M.P[k]))
        c.font, c.fill = BLUE, INP
        if fmt:
            c.number_format = fmt
    if key in notes:
        wi.cell(r, 6, " | ".join(f"{M.P[k]['short']}: {notes[key](M.P[k])}" for k in KEYS))

g0 = 4 + len(rows) + 2
wi.cell(g0, 1, "Global assumptions").font = BOLD
glob = [
    ("T0", "Booking date [A]", M.T0, "dd mmm yyyy"),
    ("sell_pct", "Selling costs, % of sale price [A]", M.SELL_PCT, PCT),
    ("sell_fixed", "Selling costs, fixed AED [A]", M.SELL_FIXED, AED),
    ("opex", "Vacancy + management + upkeep, % of gross rent [A]", M.OPEX_PCT, PCT),
    ("rg", "Rent growth a year [A]", M.RENT_GROWTH, PCT),
    ("lease", "Lease-up after handover (months) [A]", M.LEASE_UP_MONTHS, '0'),
    ("hold", "Hold after handover, exit B (years) [A]", M.HOLD_YEARS, '0'),
    ("g_cons", "Value growth a year, conservative [A]", M.GROWTH["cons"], PCT),
    ("g_base", "Value growth a year, base [A]", M.GROWTH["base"], PCT),
    ("g_opt", "Value growth a year, optimistic [A]", M.GROWTH["opt"], PCT),
]
G = {}
for i, (key, label, v, fmt) in enumerate(glob):
    r = g0 + 1 + i
    G[key] = f"Inputs!$B${r}"
    wi.cell(r, 1, label)
    c = wi.cell(r, 2, v); c.font, c.fill, c.number_format = BLUE, INP, fmt
wi.column_dimensions["A"].width = 46
for j in range(4):
    wi.column_dimensions[L(2 + j)].width = 22
wi.column_dimensions["F"].width = 120


def inp(key, j):
    return f"Inputs!${L(2 + j)}${R[key]}"


# ---------------------------------------------------------------- Schedules
wsch = wb.create_sheet("Schedules")
MAXM = max(M.P[k]["handover_m"] for k in KEYS) + 12 * M.HOLD_YEARS
wsch["A1"], wsch["A1"].font = "Payment schedules (share of price by month; shares are inputs)", Font(bold=True, size=14)
hdr = ["Month", "Date"] + [f"{M.P[k]['short']} share" for k in KEYS] + [f"{M.P[k]['short']} AED" for k in KEYS]
for j, h in enumerate(hdr):
    c = wsch.cell(3, 1 + j, h); c.font, c.fill = HF, HEAD
shares = {k: {} for k in KEYS}
for k in KEYS:
    for m, s in M.P[k]["sched"]:
        shares[k][m] = shares[k].get(m, 0) + s
S0 = 4
for m in range(MAXM + 1):
    r = S0 + m
    wsch.cell(r, 1, m)
    c = wsch.cell(r, 2, f"=EDATE({G['T0']},A{r})"); c.number_format = "mmm yyyy"
    for j, k in enumerate(KEYS):
        c = wsch.cell(r, 3 + j, shares[k].get(m, 0)); c.font, c.number_format = BLUE, '0.0%'
        c2 = wsch.cell(r, 7 + j, f"={L(3 + j)}{r}*{inp('price', j)}"); c2.number_format = AED
SE = S0 + MAXM
rt = SE + 1
wsch.cell(rt, 1, "Total").font = BOLD
for j in range(4):
    wsch.cell(rt, 3 + j, f"=SUM({L(3 + j)}{S0}:{L(3 + j)}{SE})").number_format = '0.0%'
    wsch.cell(rt, 7 + j, f"=SUM({L(7 + j)}{S0}:{L(7 + j)}{SE})").number_format = AED
MON = f"Schedules!$A${S0}:$A${SE}"
DATES = f"Schedules!$B${S0}:$B${SE}"
def PAY(j):
    return f"Schedules!${L(7 + j)}${S0}:${L(7 + j)}${SE}"
for j in range(10):
    wsch.column_dimensions[L(1 + j)].width = 16

# ---------------------------------------------------------------- Summary
wsu = wb.create_sheet("Summary")
wsu["A1"], wsu["A1"].font = "Capital required and cost of entry (AED)", Font(bold=True, size=14)
for j, k in enumerate(KEYS):
    c = wsu.cell(3, 2 + j, M.P[k]["short"]); c.font, c.fill = HF, HEAD
wsu.cell(3, 1).fill = HEAD
SU = {}
def H_(j):
    return inp("H", j)
items = [
    ("price", "Purchase price", lambda j: f"={inp('price', j)}", AED),
    ("psf", "Price per sq ft", lambda j: f"={inp('price', j)}/{inp('sqft', j)}", AED),
    ("fees", "Registration and admin fees", lambda j: f"={inp('price', j)}*{inp('fee_pct', j)}+{inp('fee_fixed', j)}", AED),
    ("rebate", "Rebate at handover", lambda j: f"={inp('price', j)}*{inp('rebate_pct', j)}", AED),
    ("total", "Total acquisition cost", lambda j: f"={L(2+j)}{{price}}+{L(2+j)}{{fees}}-{L(2+j)}{{rebate}}", AED),
    ("today", "Cash required today (booking + fees)", lambda j: f'=SUMIFS({PAY(j)},{MON},0)+{L(2+j)}{{fees}}', AED),
    ("m12", "Cash required in first 12 months (cumulative)", lambda j: f'=SUMIFS({PAY(j)},{MON},"<=12")+{L(2+j)}{{fees}}', AED),
    ("preH", "Cash required before handover (cumulative)", lambda j: f'=SUMIFS({PAY(j)},{MON},"<"&{H_(j)})+{L(2+j)}{{fees}}', AED),
    ("atH", "Payment at handover", lambda j: f'=SUMIFS({PAY(j)},{MON},{H_(j)})', AED),
    ("postH", "Instalments after handover (total)", lambda j: f'=SUMIFS({PAY(j)},{MON},">"&{H_(j)})', AED),
    ("hdate", "Handover date", lambda j: f"=EDATE({G['T0']},{H_(j)})", "mmm yyyy"),
    ("sc", "Service charge a year (estimate)", lambda j: f"={inp('sc_psf', j)}*{inp('sqft', j)}", AED),
    ("be", "Break-even resale value at handover", lambda j: f"=({L(2+j)}{{total}}+{G['sell_fixed']})/(1-{G['sell_pct']})", AED),
    ("bep", "Break-even vs purchase price", lambda j: f"={L(2+j)}{{be}}/{L(2+j)}{{price}}-1", PCT),
    ("gv", "Price at or above AED 2M (Golden Visa value test)", lambda j: f'=IF({L(2+j)}{{price}}>=2000000,"Yes","No")', None),
]
for i, (key, *_r) in enumerate(items):
    SU[key] = 4 + i
for i, (key, label, f, fmt) in enumerate(items):
    r = SU[key]
    wsu.cell(r, 1, label)
    for j in range(4):
        c = wsu.cell(r, 2 + j, f(j).format(**SU))
        if fmt:
            c.number_format = fmt
wsu.column_dimensions["A"].width = 52
for j in range(4):
    wsu.column_dimensions[L(2 + j)].width = 18
def SUM_(key, j):
    return f"Summary!${L(2 + j)}${SU[key]}"

# ---------------------------------------------------------------- Cashflows
wc = wb.create_sheet("Cashflows")
wc["A1"], wc["A1"].font = "Monthly investor cash flows (negative = paid out). Exit A: sell at handover. Exit B: hold 5 years after handover.", Font(bold=True, size=12)
wc.cell(3, 1, "Month").font = BOLD
wc.cell(3, 2, "Date").font = BOLD
COL = {}
col = 3
for j, k in enumerate(KEYS):
    for s in SC:
        for ex in ("A", "B"):
            COL[(k, s, ex)] = col
            c = wc.cell(3, col, f"{M.P[k]['short']} · {s} · exit {ex}"); c.font, c.fill = HF, HEAD
            c.alignment = Alignment(wrap_text=True)
            wc.column_dimensions[L(col)].width = 15
            col += 1
C0 = 4
for m in range(MAXM + 1):
    r = C0 + m
    wc.cell(r, 1, m)
    wc.cell(r, 2, f"=EDATE({G['T0']},A{r})").number_format = "mmm yyyy"
    for j, k in enumerate(KEYS):
        pay = f"Schedules!{L(7 + j)}{S0 + m}"
        H, fees, reb, price = H_(j), SUM_("fees", j), SUM_("rebate", j), inp("price", j)
        post = SUM_("postH", j)
        for s in SC:
            g = G[f"g_{s}"]
            rent = inp(f"rent_{s}", j)
            sc = SUM_("sc", j)
            # exit A
            fa = (f"=IF($A{r}>{H},0,-{pay}-IF($A{r}=0,{fees},0)"
                  f"+IF($A{r}={H},{reb}-{post}+{price}*(1+{g})^({H}/12)*(1-{G['sell_pct']})-{G['sell_fixed']},0))")
            # exit B
            end = f"({H}+12*{G['hold']})"
            fb = (f"=IF($A{r}>{end},0,-{pay}-IF($A{r}=0,{fees},0)+IF($A{r}={H},{reb},0)"
                  f"+IF(AND($A{r}>={H}+{G['lease']},$A{r}<={end}),"
                  f"({rent}*(1+{G['rg']})^INT(($A{r}-{H}-{G['lease']})/12)*(1-{G['opex']})-{sc})/12,0)"
                  f"+IF($A{r}={end},{price}*(1+{g})^({end}/12)*(1-{G['sell_pct']})-{G['sell_fixed']},0))")
            wc.cell(r, COL[(k, s, "A")], fa).number_format = AED
            wc.cell(r, COL[(k, s, "B")], fb).number_format = AED
CE = C0 + MAXM
wc.freeze_panes = "C4"

# ---------------------------------------------------------------- Returns
wr = wb.create_sheet("Returns")
wr["A1"], wr["A1"].font = "Returns by scenario (indicative; not guaranteed)", Font(bold=True, size=14)
hd = ["Project", "Scenario", "Value growth / yr", "Annual rent", "Gross yield", "Net rent (yr 1)", "Net yield on cost",
      "Exit A profit", "Exit A ROIC", "Exit A IRR", "Exit B profit", "Exit B cash put in", "Exit B ROIC", "Exit B IRR"]
for j, h in enumerate(hd):
    c = wr.cell(3, 1 + j, h); c.font, c.fill = HF, HEAD
    wr.column_dimensions[L(1 + j)].width = 16
RR = {}
r = 4
dates = f"Cashflows!$B${C0}:$B${CE}"
for j, k in enumerate(KEYS):
    for s in SC:
        RR[(k, s)] = r
        ca = L(COL[(k, s, "A")]); cb = L(COL[(k, s, "B")])
        A_ = f"Cashflows!${ca}${C0}:${ca}${CE}"
        B_ = f"Cashflows!${cb}${C0}:${cb}${CE}"
        vals = [M.P[k]["short"], s, f"={G['g_' + s]}", f"={inp('rent_' + s, j)}",
                f"=D{r}/{inp('price', j)}", f"=D{r}*(1-{G['opex']})-{SUM_('sc', j)}", f"=F{r}/{SUM_('total', j)}",
                f"=SUM({A_})", f'=H{r}/-SUMIF({A_},"<0")', f"=XIRR({A_},{dates})",
                f"=SUM({B_})", f'=-SUMIF({B_},"<0")', f"=K{r}/L{r}", f"=XIRR({B_},{dates})"]
        fm = [None, None, PCT, AED, PCT, AED, PCT, AED, PCT, PCT, AED, AED, PCT, PCT]
        for c_, (v, f) in enumerate(zip(vals, fm)):
            c = wr.cell(r, 1 + c_, v)
            if f:
                c.number_format = f
        r += 1

# ---------------------------------------------------------------- Coverage
wv = wb.create_sheet("Coverage")
wv["A1"], wv["A1"].font = "SAMANA projects: can rent pay the post-handover instalments? (first full rent year)", Font(bold=True, size=13)
hd = ["Project", "Scenario", "Instalments due in year", "Net rent in year", "Covered by rent", "Investor funds personally"]
for j, h in enumerate(hd):
    c = wv.cell(3, 1 + j, h); c.font, c.fill = HF, HEAD
    wv.column_dimensions[L(1 + j)].width = 24
VR = {}
r = 4
for j, k in enumerate(KEYS):
    if k not in ("dt1", "sh2"):
        continue
    for s in SC:
        VR[(k, s)] = r
        lo = f"{H_(j)}+{G['lease']}"
        inst = f'=SUMIFS({PAY(j)},{MON},">="&({lo}),{MON},"<="&({lo}+11))'
        vals = [M.P[k]["short"], s, inst, f"=Returns!F{RR[(k, s)]}", f"=D{r}/C{r}", f"=MAX(C{r}-D{r},0)"]
        for c_, v in enumerate(vals):
            c = wv.cell(r, 1 + c_, v)
            c.number_format = PCT if c_ == 4 else AED
        r += 1

# ---------------------------------------------------------------- Aldar promotion
wp = wb.create_sheet("Aldar promotion")
wp["A1"], wp["A1"].font = "The Wilds Residences: same unit and price, standard terms vs Aldar offer (09 Nov 2026)", Font(bold=True, size=13)
j = KEYS.index("wilds")
for c_, h in enumerate(["Item", "Standard terms", "Aldar offer", "Difference", "Status"]):
    c = wp.cell(3, 1 + c_, h); c.font, c.fill = HF, HEAD
pr = inp("price", j)
prow = [
    ("Price", f"={pr}", f"={pr}", "Same unit, same price basis"),
    ("Booking 10%", f"={pr}*0.1", f"={pr}*0.1", ""),
    ("DLD fee 4%", f"={pr}*0.04", "=0", "Confirmed once the SPA is signed"),
    ("Admin fee [A]", "=4200", "=4200", "Assumed payable in both cases"),
    ("Cash required today", "=B5+B6+B7", "=C5+C6+C7", ""),
    ("Rebate at handover (2%)", "=0", f"={pr}*0.02", "Conditional: paid at handover, Jun 2030"),
    ("Total acquisition cost", "=B4+B6+B7-B9", "=C4+C6+C7-C9", ""),
    ("1-year AMC waiver (est., [A] 1 yr service charge)", "=0", f"={SUM_('sc', j)}", "Conditional; value is an estimate"),
]
for i, (a, b, c, st) in enumerate(prow):
    rr = 4 + i
    wp.cell(rr, 1, a); wp.cell(rr, 2, b).number_format = AED; wp.cell(rr, 3, c).number_format = AED
    wp.cell(rr, 4, f"=B{rr}-C{rr}").number_format = AED; wp.cell(rr, 5, st)
wp.cell(13, 1, "Saving on total acquisition cost").font = BOLD
wp.cell(13, 4, "=D10").number_format = AED
wp.cell(14, 1, "Saving as % of price").font = BOLD
wp.cell(14, 4, f"=D10/{pr}").number_format = PCT
wp.cell(16, 1, "Eligibility: The Wilds Residences units quoted in Aldar sales offers dated 09 Nov 2026; subject to availability; "
               "non-binding until an SPA is signed; 'valid while units last' (no fixed expiry date stated).")
wp.column_dimensions["A"].width = 52
for c_ in "BCD":
    wp.column_dimensions[c_].width = 18
wp.column_dimensions["E"].width = 44

# ---------------------------------------------------------------- Market evidence (static)
wm = wb.create_sheet("Market evidence")
wm["A1"], wm["A1"].font = "Market evidence used for relative value and rents (see Source_Register_v4.md for links)", Font(bold=True, size=13)
ev = [
    ("Project", "Metric", "Value", "Type", "Source, date"),
    ("Naseem AlJurf", "Project price per sq ft (3 BR)", 1540, "[L]", "Bayut listing, Dec 2026"),
    ("Naseem AlJurf", "AlJurf listings, median asking per sq ft", 889, "[L]", "UDProperty / FazWaz, 2026 (mostly villas and plots)"),
    ("Naseem AlJurf", "Rental evidence", "None found", "", "Searches Dec 2026"),
    ("The Wilds", "Project price per sq ft (3 BR)", 1588, "[Q]", "Aldar sales offer 09 Nov 2026"),
    ("The Wilds", "Majan median sale price per sq ft, 12 months", 1504, "[M]", "DLD snapshot, May 2026 (Dubai Property Lab)"),
    ("The Wilds", "Majan sale transactions, 12 months", 6192, "[M]", "Property Finder area insights, 2026 (+96% y/y)"),
    ("The Wilds", "Majan 3 BR apartment average rent", 130000, "[M]", "Property Finder, 2026"),
    ("Downtown One", "Project price per sq ft (unit 1605)", 1641, "[Q]", "SAMANA offer SO-563279, 11 Dec 2026"),
    ("Downtown One", "Downtown Jebel Ali price per sq ft, 12 months", 1326, "[M]", "Dubai Property Lab (466 transactions), 2026"),
    ("Downtown One", "2 BR rent contract, 1,026 sq ft (Suburbia)", 68250, "[M]", "Property Finder transactions, May 2026"),
    ("Downtown One", "2 BR rent contract, 1,207 sq ft (Suburbia)", 79000, "[M]", "Property Finder transactions, 2026"),
    ("South Haven 2", "Project price per sq ft (2 BR, asking)", 1242, "[L]", "Broker asking prices, Oct 2026"),
    ("South Haven 2", "Dubai South average price per sq ft, all homes", 1656, "[M]", "Anarock via Khaleej Times, Jan-Aug 2026"),
    ("South Haven 2", "Dubai South apartment resale average per sq ft", 1401, "[M]", "Metropolitan resale report, Q3 2026"),
    ("South Haven 2", "Dubai South average annual rent, all homes", 82063, "[M]", "Anarock via Equitybulls, Jan-Aug 2026"),
]
for i, row in enumerate(ev):
    for c_, v in enumerate(row):
        c = wm.cell(3 + i, 1 + c_, v)
        if i == 0:
            c.font, c.fill = HF, HEAD
        elif isinstance(v, (int, float)):
            c.number_format = AED
for c_, w in zip("ABCDE", (18, 48, 14, 8, 60)):
    wm.column_dimensions[c_].width = w

wb.save(OUT)
# map of cells the verifier reads
import json
json.dump(dict(SU=SU, RR={f"{k}|{s}": v for (k, s), v in RR.items()},
               VR={f"{k}|{s}": v for (k, s), v in VR.items()}, keys=KEYS),
          open(os.path.join(HERE, "xlsx_map.json"), "w"))
print("wrote", OUT)
