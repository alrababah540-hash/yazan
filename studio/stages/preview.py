"""Preview stills of export/site.glb rendered by the studio viewer (headless Chromium, SwiftShader).

Writes renders/preview.png (materials), renders/preview_provenance.png (provenance colours) and
renders/preview.json (scene stats, console errors, a scripted first-person walk check).
"""
from ..core.capture import capture, tools_missing

TITLE = "Preview stills (viewer, headless)"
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
    p.path("renders", "preview.json").write_text(json.dumps(res, indent=1))
    w = res["walk_test"]
    return {"outputs": ["renders/preview.png", "renders/preview_provenance.png", "renders/preview.json"],
            "meshes": res["stats"]["meshes"], "draw_calls": res["stats"]["calls"], "triangles": res["stats"]["triangles"],
            "by_status": res["stats"]["by_status"],
            "walk_test": {"moved_m": round(w["moved"], 2), "eye_height_m": round(w["eye"], 2), "feet_y_m": round(w["feetY"], 3)}}
