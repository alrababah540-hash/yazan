"""Generates projects/makers-district/architecture/*.json (Phase 5, reference detail pass 1).
Run from the repo root: python3 projects/makers-district/models/reconstruction/gen_architecture_pass1.py
Every value below was read off a registered source (see docs/phase5_reference_collection.md and the notes)."""
import json, pathlib
P = pathlib.Path(__file__).resolve().parents[2]
BR = "brochures/IMKAN_Sunstone_E-Brochure_Eng.pdf"
AD = "references/archdaily_pixel_jwallis_"
def F(v, st, src, note=""):
    d = {"value": v, "status": st, "source": src}
    if note: d["note"] = note
    return d
P7 = f"{BR}#p7"
COUNT_NOTE = "storeys counted on brochure p7 by vertical autocorrelation of the band rhythm (waterline to roof): {n} → pitch = modelled top {top} u / {n}"
def bands(bid, masses, n, top, colour, glazing, depth, srcs, appearance, cls="reference", th=0.6, start=None, count_src=P7):
    p = {"pitch": F(round(top / n, 2), "estimated", count_src, COUNT_NOTE.format(n=n, top=top)),
         "depth": F(depth, "estimated", srcs[0], "balcony/band projection judged on the reference image (model units)"),
         "thickness": F(th, "estimated", srcs[0], "band thickness judged on the reference"),
         "color": F(colour, "conceptual", srcs[0], "band colour as rendered/modelled; real finish not specified"),
         "glazing_color": F(glazing, "conceptual", srcs[0], "glazing tone as rendered; real glass not specified")}
    if start is not None: p["start"] = F(start, "estimated", srcs[0], "first band above the mass base")
    return {"id": "bands", "element": "bands", "class": cls, "masses": masses, "params": p,
            "appearance": F(appearance, "conceptual", ", ".join(srcs)), "sources": srcs}
docs = {}
# ---------------- Pixel (built: MVRDV 2024) : as-built photos -> estimated
PIX_CENTRE = [-35.0, -6.0]   # centroid of the 7 traced Pixel towers = the central plaza
for bid, top in [("P01", 88), ("P02", 104), ("P03", 78), ("P04", 97), ("P05", 74), ("P06", 90), ("P07", 65)]:
    docs[bid] = {"building": bid, "units": "model_units",
      "identity": F("Pixel (MVRDV), one of its 7 towers", "estimated", "references/imkan_makers_district_pixel_aerial.jpg",
                    "7 traced towers = Pixel cluster (brochure p9 zone label; IMKAN and MVRDV: 7 towers around a central plaza)"),
      "skins": [
        {"id": "outer_grid", "element": "grid", "class": "reference", "masses": ["*"],
         "params": {"row_pitch": F(4.0, "estimated", AD + "13.jpg", "≈26 storeys counted on the tallest tower (photo 13, 24 window rows above the podium + 2); P02 top 104 u / 26; same storey height assumed for all 7 towers"),
                    "col_pitch": F(4.0, "estimated", AD + "07.jpg", "square window bays: bay width ≈ storey height on photo 7"),
                    "frame_color": F("#cab6a9", "estimated", AD + "07.jpg", "median of the lit concrete panels on photos 7 and 33 (lighting shifts it)"),
                    "window_color": F("#1d2023", "estimated", AD + "07.jpg", "median of the window openings on photo 7"),
                    "window_ratio": F(0.55, "estimated", AD + "07.jpg", "window width / bay width on photo 7")},
         "appearance": F("imprinted concrete panels (artist Nicole Martens) with a regular grid of square punched windows", "estimated", AD + "07.jpg, " + AD + "13.jpg"),
         "sources": [AD + "07.jpg", AD + "13.jpg", AD + "18.jpg"],
         "note": "outer facade of every face; the stepped 'pixel' boxes on the plaza side are massing that is not modelled yet"},
        {"id": "plaza_tiles", "element": "tiles", "class": "estimated", "masses": ["*"], "faces": {"toward": PIX_CENTRE, "z_to": 40},
         "params": {"row_pitch": F(2.0, "estimated", AD + "33.jpg", "tile course ≈ half a storey on photo 33"),
                    "col_pitch": F(2.0, "estimated", AD + "33.jpg", "tile width ≈ half a bay"),
                    "palette": F(["#dac5b3", "#d6a884", "#a3b0b1", "#a1a9a2", "#c9b8c4", "#8397a7"], "estimated", AD + "33.jpg",
                                 "k-means of the tile screens on photo 33; the architect describes 14 pastel colours, so this is a subset"),
                    "seed": int(bid[1:]) * 7},
         "appearance": F("shade screens of pastel ceramic tiles in a chequer with glazing on the plaza-facing faces", "estimated", AD + "33.jpg, " + AD + "37.jpg"),
         "sources": [AD + "33.jpg", AD + "37.jpg", AD + "20.jpg"],
         "note": "faces whose outward normal points at the plaza centre, up to 40 u (lower third, where the photos show the screens); exact extent per tower not traced"}]}
# ---------------- Waterfront
W_SRC = [P7, "model_photos/model_photo_1999.jpg", f"{BR}#p56"]
for bid, n, top, tower_base in [("W01", 39.5, 171, 30), ("W02", 39.8, 168, 40), ("W03", 41.6, 167, 40)]:
    pitch = round(top / n, 2)
    docs[bid] = {"building": bid, "units": "model_units", "skins": [
        {"id": "tower_grid", "element": "grid", "class": "reference", "masses": ["T"],
         "params": {"row_pitch": F(pitch, "estimated", P7, COUNT_NOTE.format(n=n, top=top)),
                    "col_pitch": F(3.0, "estimated", "model_photos/model_photo_1999.jpg", "narrow vertical bays between fins on the sales model"),
                    "frame_color": F("#d9d9d6", "conceptual", "model_photos/model_photo_1999.jpg", "white fins/frames of the sales model"),
                    "window_color": F("#2b3440", "conceptual", P7, "dark glazing as rendered on p7/p56"),
                    "window_ratio": F(0.6, "estimated", "model_photos/model_photo_1999.jpg")},
         "appearance": F("rectangular grid of glazing between vertical fins; IMKAN crown on one tower (p7)", "conceptual", ", ".join(W_SRC)),
         "sources": W_SRC},
        bands(bid, ["P"], n, top, "#e9e6df", "#38404a", 0.4, ["model_photos/model_photo_1999.jpg", P7],
              "podium with continuous horizontal stripes", th=0.5)]}
docs["W04"] = {"building": "W04", "units": "model_units",
    "identity": F("Sunstone (IMKAN)", "conceptual", f"{BR}#p3", "identification confirmed by the user 2026-12-08 (name in site.json is confirmed); appearance from brochure renders"),
    "skins": [bands("W04", ["*"], 32.1, 141, "#f1efe9", "#4b5563", 1.5, [f"{BR}#p3", P7, "model_photos/model_photo_2000.jpg", f"{BR}#p12"],
                    "continuous curved white balcony bands with a wave rhythm over dark glazing; two slabs joined at the top; bronze podium (p3, p12)")],
    "note": "the twin slabs joined by a bridge at the top are massing (not in this layer; proposed separately)"}
docs["W05"] = {"building": "W05", "units": "model_units",
    "identity": F("The Artery (IMKAN), candidate", "estimated", "references/imkan_the_artery_hero.jpg",
                  "official IMKAN render shows a stacked-block tower with lilac soffits beside Pixel and a banded slab tower; matches W05's stacked blocks with coloured bands (model photos 2000/2001). Needs the user's confirmation"),
    "skins": [bands("W05", ["*"], 30.2, 142, "#f3f1ee", "#7fa3c4", 1.6, ["references/imkan_the_artery_hero.jpg", P7, "model_photos/model_photo_2001.jpg"],
                    "stacked offset blocks of curved white balcony slabs over light-blue glazing, lilac soffits (official render)")],
    "note": "pitch from p7 has a weak rhythm (autocorrelation 0.21): low confidence; the offset blocks themselves are massing and not modelled"}
# ---------------- Southern point
S_SRC = [P7, f"{BR}#p56", "model_photos/model_photo_2008.jpg", "model_photos/model_photo_2010.jpg"]
docs["S02"] = {"building": "S02", "units": "model_units", "skins": [bands("S02", ["T"], 52.8, 225, "#efeae2", "#3b3f46", 1.0, S_SRC,
    "thin continuous horizontal balcony fins following the twist, dark glazing between", th=0.45, start=0)]}
docs["S03"] = {"building": "S03", "units": "model_units", "skins": [bands("S03", ["T"], 37.1, 168, "#efeae2", "#3b3f46", 1.0, S_SRC,
    "thin continuous horizontal balcony fins following the twist, dark glazing between", th=0.45, start=0)]}
MEAN = "pitch by analogy: mean of the counted towers (4.0–4.7 u), not counted on this building"
def analog(bid, masses, srcs, appearance):
    s = bands(bid, masses, 1, 4.3, "#efeae2", "#3b3f46", 0.9, srcs, appearance, cls="estimated", th=0.45, start=0)
    s["params"]["pitch"] = F(4.3, "estimated", srcs[0], MEAN)
    return s
docs["S05"] = {"building": "S05", "units": "model_units", "skins": [analog("S05", ["B1", "B2", "B3", "B4"], ["model_photos/model_photo_2005.jpg", P7, "model_photos/model_photo_2006.jpg"],
    "stacked blocks with continuous horizontal bands")]}
docs["S06"] = {"building": "S06", "units": "model_units", "skins": [analog("S06", ["T"], ["model_photos/model_photo_2006.jpg", "model_photos/model_photo_2007.jpg"],
    "curved slab with continuous horizontal bands")]}
out = P / "architecture"; out.mkdir(exist_ok=True)
for bid, d in docs.items():
    (out / f"{bid}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print(len(docs), "files")
