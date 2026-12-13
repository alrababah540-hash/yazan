"""Recalculates Financial_Model_v4.xlsx in LibreOffice and checks every key output against model_v4.py."""
import json, os, subprocess, tempfile, shutil
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Financial_Model_v4.xlsx")
res = json.load(open(os.path.join(HERE, "results_v4.json")))
mp = json.load(open(os.path.join(HERE, "xlsx_map.json")))

tmp = tempfile.mkdtemp()
subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", tmp, SRC],
               check=True, capture_output=True)
wb = load_workbook(os.path.join(tmp, os.path.basename(SRC)), data_only=True)
su, rt, cv = wb["Summary"], wb["Returns"], wb["Coverage"]

checks, bad = 0, []
def cmp(label, x, y, tol):
    global checks
    checks += 1
    if x is None or y is None or abs(x - y) > tol:
        bad.append(f"{label}: excel={x} python={y}")

for j, k in enumerate(mp["keys"]):
    r = res[k]
    col = 2 + j
    g = lambda key: su.cell(mp["SU"][key], col).value
    for key, py in [("price", r["price"]), ("psf", r["psf"]), ("fees", r["fees"]), ("rebate", r["rebate"]),
                    ("total", r["total_cost"]), ("today", r["cash_today"]), ("m12", r["first12"]),
                    ("preH", r["before_handover"]), ("atH", r["at_handover"]), ("postH", r["after_handover"]),
                    ("sc", r["service_charge"]), ("be", r["breakeven_value"]), ("bep", r["breakeven_pct"])]:
        cmp(f"{k}.{key}", g(key), py, 0.01 if key != "bep" else 1e-6)
    for s in ("cons", "base", "opt"):
        row = mp["RR"][f"{k}|{s}"]
        x = r["scen"][s]
        cmp(f"{k}.{s}.gross", rt.cell(row, 5).value, x["gross_yield"], 1e-9)
        cmp(f"{k}.{s}.netyield", rt.cell(row, 7).value, x["net_yield"], 1e-9)
        cmp(f"{k}.{s}.A.profit", rt.cell(row, 8).value, x["exitA"]["profit"], 0.5)
        cmp(f"{k}.{s}.A.roic", rt.cell(row, 9).value, x["exitA"]["roic"], 1e-6)
        cmp(f"{k}.{s}.A.irr", rt.cell(row, 10).value, x["exitA"]["irr"], 5e-4)
        cmp(f"{k}.{s}.B.profit", rt.cell(row, 11).value, x["exitB"]["profit"], 0.5)
        cmp(f"{k}.{s}.B.roic", rt.cell(row, 13).value, x["exitB"]["roic"], 1e-6)
        cmp(f"{k}.{s}.B.irr", rt.cell(row, 14).value, x["exitB"]["irr"], 5e-4)
        if k in ("dt1", "sh2"):
            vr = mp["VR"][f"{k}|{s}"]
            cmp(f"{k}.{s}.inst", cv.cell(vr, 3).value, x["inst_yr1"], 0.01)
            cmp(f"{k}.{s}.cover", cv.cell(vr, 5).value, x["cover"], 1e-9)

pp = wb["Aldar promotion"]
cmp("promo.saving", pp["D13"].value, res["_promo"]["saving_total"], 0.01)
cmp("promo.today_std", pp["B8"].value, res["_promo"]["standard"]["cash_today"], 0.01)
cmp("promo.today_promo", pp["C8"].value, res["_promo"]["promo"]["cash_today"], 0.01)
shutil.rmtree(tmp)
print(f"{checks} checks, {len(bad)} mismatches")
for b in bad:
    print("  ", b)
raise SystemExit(1 if bad else 0)
