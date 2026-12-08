"""Preview stills of export/site.glb rendered by the studio viewer (headless Chromium, SwiftShader).

Writes renders/preview.png (materials), renders/preview_provenance.png (provenance colours),
renders/preview.json (scene stats, console errors, a scripted first-person walk check) and the named views
renders/model_<view>.png: aerial top-down (plain and labelled), four perspectives, a low view, provenance.
"""
from ..core import calibration
from ..core.capture import capture, tools_missing

TITLE = "Preview stills: aerial, perspectives, provenance (viewer, headless)"
VIEWS = "top,label:top,persp_a,persp_b,persp_c,persp_d,low_a,prov:persp_a,label:persp_b"
REQUIRES = ["export"]


def available(p):
    why = tools_missing()
    if why:
        return False, why
    if not p.path("export", "site.glb").is_file():
        return False, "no export/site.glb yet (run export)"
    return True, ""


def run(p, progress):
    import json
    out = p.path("renders", "preview.png")
    out.parent.mkdir(exist_ok=True)
    progress(0.2, "rendering stills")
    res = capture(p, "still", out, "material,provenance")
    if res["console_errors"]:
        raise RuntimeError(f"viewer console errors: {res['console_errors'][:3]}")
    progress(0.6, "aerial and perspective views")
    views = capture(p, "views", p.path("renders", "model.png"), VIEWS)
    if views["console_errors"]:
        raise RuntimeError(f"viewer console errors: {views['console_errors'][:3]}")
    res["views"] = {k: v.split(str(p.root) + "/")[-1] for k, v in views["shots"].items()}
    p.path("renders", "preview.json").write_text(json.dumps(res, indent=1))
    w = res["walk_test"]
    return {"outputs": ["renders/preview.png", "renders/preview_provenance.png", "renders/preview.json"] + sorted(res["views"].values()),
            "meshes": res["stats"]["meshes"], "draw_calls": res["stats"]["calls"], "triangles": res["stats"]["triangles"],
            "by_status": res["stats"]["by_status"],
            "units": calibration.describe(p),
            # the scripted walk only checks that walk mode works; in an uncalibrated model its distances are model units
            "walk_test": ({"moved_m": round(w["moved"], 2), "eye_height_m": round(w["eye"], 2), "feet_y_m": round(w["feetY"], 3)}
                          if not (calibration.units(p) == "model_units" and not calibration.is_calibrated(p)) else
                          {"moved_u": round(w["moved"], 2), "eye_height_u": round(w["eye"], 2), "feet_y_u": round(w["feetY"], 3)})}
