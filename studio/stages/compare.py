"""Compare the massing model with the original footage, and write the buildings report.

For every registered camera (video frame or photo) the building masses from site.json are projected
with that camera's pose and lens (models/reconstruction/cameras.json) and drawn over the image:
    renders/compare/overview_<n>.jpg   frame | frame + model overlay, for views spread around the model
    renders/compare/<ID>.jpg           the building over the 4 frames that see it best
    docs/buildings_report.md / .json   per building: name, group, status of footprint/height/position,
                                       completeness, frames it is visible in, notes
The overlay is the reconstruction check: an outline that drifts off the building in the footage is a
geometry error to correct in the editor. Nothing here changes geometry.
"""
import json
import math
import shutil

from ..core import calibration, facts
from ..core import reconstruction as R

TITLE = "Compare model with footage + buildings report"
REQUIRES = []
COLORS = {"confirmed": (91, 158, 46), "measured": (209, 111, 47), "estimated": (26, 162, 227), "conceptual": (196, 92, 142),
          "placeholder": (61, 71, 201)}     # BGR, same hues as the viewer


def available(p):
    if not R.load(p, "cameras.json"):
        return False, "no cameras yet (run detect)"
    if not json.loads(p.path("site.json").read_text()).get("buildings"):
        return False, "site.json has no buildings yet"
    return True, ""


def _buildings(p):
    site = json.loads(p.path("site.json").read_text())
    out = []
    for e in site["buildings"]:
        spec = json.loads(p.path(e["spec"]).read_text())
        out.append((e, spec, R.world_masses(e, spec)))
    return site, out


def _mass_faces(m):
    """Side quads + top polygon of a mass, in site coords (3D)."""
    rings = R.mass_rings(m)
    faces = []
    n = len(m["footprint"])
    for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append([(*r0[i], z0), (*r0[j], z0), (*r1[j], z1), (*r1[i], z1)])
    z, top = rings[-1]
    faces.append([(*q, z) for q in top])
    return faces


def _weakest(spec, entry):
    sts = [f["status"] for _, f in facts.walk(spec)] + [f["status"] for _, f in facts.walk({k: v for k, v in entry.items() if k != "edited"})]
    return min(sts, key=facts.RANK.get) if sts else "placeholder"


def _visibility(cam, masses):
    """Fraction of the building's sample points (footprint corners at base/top) inside the image and in front."""
    import numpy as np
    pts = []
    for m in masses:
        for z, ring in R.mass_rings(m, segments=2):
            pts += [(x, y, z) for x, y in ring]
    uv, d = R.project(cam, np.array(pts))
    ok = (d > 0) & (uv[:, 0] >= 0) & (uv[:, 0] < cam["width"]) & (uv[:, 1] >= 0) & (uv[:, 1] < cam["height"])
    return float(ok.mean()), uv, d


def _overlay(p, cam, items, highlight=None):
    """Draw masses over the camera's view image (painter's order: far faces first). Returns BGR image."""
    import cv2
    import numpy as np
    im = cv2.imread(str(p.path(cam["image"])))
    s = cam["image_scale"]
    polys = []
    for bid, status, masses in items:
        for m in masses:
            for f in _mass_faces(m):
                uv, d = R.project(cam, np.array(f))
                if (d <= 0).any():
                    continue
                polys.append((float(d.mean()), bid, status, (uv * s).astype(np.int32)))
    polys.sort(key=lambda t: -t[0])
    # Overview: every mass tinted by status. Per-building sheet: only the selected building is tinted, the others
    # are thin outlines, so the footage under the building being checked stays readable.
    fill = im.copy()
    for _, bid, status, poly in polys:
        if highlight is None or bid == highlight:
            cv2.fillPoly(fill, [poly], (0, 255, 255) if bid == highlight else COLORS.get(status, (200, 200, 200)))
    out = cv2.addWeighted(fill, 0.25, im, 0.75, 0)
    for _, bid, status, poly in polys:
        if bid != highlight:
            cv2.polylines(out, [poly], True, (255, 255, 255) if highlight is None else (190, 190, 190), 1, cv2.LINE_AA)
    for _, bid, status, poly in polys:
        if bid == highlight:
            cv2.polylines(out, [poly], True, (0, 255, 255), 2, cv2.LINE_AA)
    return out


def _label(im, text):
    import cv2
    cv2.rectangle(im, (0, 0), (im.shape[1], 22), (20, 20, 20), -1)
    cv2.putText(im, text[:90], (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (240, 240, 240), 1, cv2.LINE_AA)
    return im


def run(p, progress):
    import cv2
    import numpy as np
    cams = R.load(p, "cameras.json")["cameras"]
    site, blds = _buildings(p)
    items = [(e["id"], _weakest(spec, e), masses) for e, spec, masses in blds]
    out = p.path("renders", "compare")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    progress(0.1, "overview comparisons")
    # one camera per view group (the most central in time/sequence), then fill to 8 spread along the list
    chosen, seen = [], set()
    for c in cams:
        if c["kind"] == "video_frame" and c["view_group"] not in seen:
            seen.add(c["view_group"])
            chosen.append(c)
    vids = [c for c in cams if c["kind"] == "video_frame"]
    for k in range(8):
        c = vids[int(k * (len(vids) - 1) / 7)] if vids else None
        if c and c not in chosen:
            chosen.append(c)
    chosen += [c for c in cams if c["kind"] == "photo"][:4]
    overview = []
    for k, c in enumerate(chosen):
        a = _label(cv2.imread(str(p.path(c["image"]))), f"footage: {c['source']}")
        b = _label(_overlay(p, c, items), f"model overlay ({c['view_group']})")
        name = f"overview_{k:02d}.jpg"
        cv2.imwrite(str(out / name), np.hstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        overview.append({"image": f"renders/compare/{name}", "camera": c["name"], "source": c["source"]})

    progress(0.4, "per-building comparisons")
    report = []
    for k, (e, spec, masses) in enumerate(blds):
        bid = e["id"]
        vis = []
        for c in cams:
            frac, uv, d = _visibility(c, masses)
            if frac >= 0.6:
                vis.append((frac, c))
        vis.sort(key=lambda t: (-t[0], t[1]["name"]))
        # pick 4 views with different azimuths
        pick = []
        for frac, c in vis:
            if all(abs((c["view_azimuth_deg"] - q["view_azimuth_deg"] + 180) % 360 - 180) > 20 for q in pick):
                pick.append(c)
            if len(pick) == 4:
                break
        tiles = []
        for c in pick:
            t = _label(_overlay(p, c, items, highlight=bid), f"{bid}: {c['source']}")
            tiles.append(cv2.resize(t, (int(t.shape[1] * 540 / t.shape[0]), 540)))
        if tiles:
            cv2.imwrite(str(out / f"{bid}.jpg"), np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 85])
        st = {}
        for key, label in (("footprint", "footprint"), ("height", "height"), ("twist_deg", "twist")):
            vals = [m[key]["status"] for m in spec.get("masses", []) if isinstance(m.get(key), dict)]
            if vals:
                st[label] = min(vals, key=facts.RANK.get)
        st["position"] = e["position"]["status"]
        top = max((m["base"] + m["height"] for m in masses), default=0)
        # simplifications declared in the fact notes ("drawn as …", "… not modelled") belong in the report
        simpl = sorted({n.strip() for _, f in facts.walk(spec) for n in str(f.get("note", "")).split(";")
                        if "not modelled" in n or "drawn as" in n})
        report.append({"id": bid, "name": e.get("name") or spec.get("name"), "group": e.get("group", ""),
                       "name_status": e.get("name_status", "estimated") if (e.get("name") or spec.get("name")) else "unnamed",
                       "description": spec.get("evidence", {}).get("method", ""), "simplifications": simpl,
                       "overall": _weakest(spec, e), "status": st, "completeness": spec.get("completeness", "partial"),
                       "masses": len(masses), "top_u": round(top, 1), "twist": any(m.get("twist_deg") for m in masses),
                       "visible_in": len(vis), "compare_image": f"renders/compare/{bid}.jpg" if tiles else None,
                       "evidence": spec.get("evidence", {}), "notes": spec.get("notes", ""), "revision": e.get("revision", 0),
                       "edited": e.get("edited")})
        progress(0.4 + 0.5 * (k + 1) / len(blds), f"{bid}")

    progress(0.92, "report")
    units = calibration.describe(p)
    p.path("docs", "buildings_report.json").write_text(json.dumps({"units": units, "buildings": report, "overview": overview}, indent=1))
    p.path("docs", "buildings_report.md").write_text(_markdown(p, units, report, site))
    counts = {}
    for r in report:
        counts[r["overall"]] = counts.get(r["overall"], 0) + 1
    return {"buildings": len(report), "by_overall_status": counts, "overview_images": len(overview),
            "outputs": ["renders/compare/", "docs/buildings_report.md", "docs/buildings_report.json"]}


def _fmt(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def _markdown(p, units, report, site):
    cal = calibration.get(p)
    model_units = site.get("units", "m") == "model_units"
    mpu = (cal["metres_per_unit"] if cal["status"] == "calibrated" else None) if model_units else 1.0
    L = [f"# Buildings report: {p.config['name']}", "",
         f"Units: **{units}**.", "",
         "Status per building is the weakest status of the facts it is built from. `confirmed` needs an official",
         "drawing or developer figure; with only model footage the best possible status is `measured` (and, before",
         "calibration, only in relative model units).", "",
         "| id | name (status) | what it is | group | overall | footprint | height | twist | completeness | "
         + ("top (u) | top (m) |" if model_units else "top (m) |") + " frames | simplifications / notes |",
         "|---|---|---|---|---|---|---|---|---|" + ("---|---|" if model_units else "---|") + "---|---|"]
    for r in report:
        top_m = f"{r['top_u'] * mpu:.0f}" if mpu else "uncalibrated"
        tops = f"{r['top_u']:.0f} | {top_m}" if model_units else top_m
        name = f"{r['name']} ({r['name_status']})" if r["name"] else "— (unnamed: no source names it)"
        notes = "; ".join(r["simplifications"] + ([r["notes"]] if r["notes"] else []))
        L.append(f"| {r['id']} | {name} | {r['description']} | {r['group']} | **{r['overall']}** | {r['status'].get('footprint', '—')} | "
                 f"{r['status'].get('height', '—')} | {r['status'].get('twist', '—')} | {r['completeness']} | {tops} | "
                 f"{r['visible_in']} | {notes.replace('|', '/')} |")
    by = {}
    for r in report:
        by.setdefault(r["overall"], []).append(r["id"])
    L += ["", "## Summary", ""]
    for s in facts.STATUSES:
        if s in by:
            L.append(f"- **{s}**: {len(by[s])} ({', '.join(by[s])})")
    inc = [r["id"] for r in report if r["completeness"] != "complete"]
    L += [f"- **incomplete or partial**: {len(inc)} ({', '.join(inc) or '—'})", "",
          "Comparison images: `renders/compare/<id>.jpg` (the building highlighted in yellow over the frames that see it best)",
          "and `renders/compare/overview_*.jpg` (footage | model overlay).", ""]
    return "\n".join(L)
