"""Building geometry layers, corrections and their history (used by the editor API and the CLI).

Three layers, all in the site frame (model units for uncalibrated reconstructions):
  candidates      models/reconstruction/detected.json        raw automatic clusters (machine output, never edited)
  reconstruction  models/reconstruction/reconstructed.json   snapshot of the traced reconstruction (site entries +
                                                             building specs) as delivered by the reconstruction pass
  corrected       site.json + buildings/*.json               the authority; manual corrections are written here
Every save/reset appends {time, who, building, note, before, after} to docs/geometry_log.jsonl, so any
manual correction can be traced and undone. "Reset" restores a building from the reconstruction snapshot.
"""
import hashlib
import json

from . import calibration, facts, schemas
from . import reconstruction as R
from .project import now
from .sources import Sources

LOG = ("docs", "geometry_log.jsonl")


def _site(p):
    return json.loads(p.path("site.json").read_text())


def _write_site(p, site):
    tmp = p.path("site.json.tmp")
    tmp.write_text(json.dumps(site, indent=1, ensure_ascii=False) + "\n")
    tmp.replace(p.path("site.json"))


def _spec(p, entry):
    f = p.path(entry["spec"])
    return json.loads(f.read_text()) if f.is_file() else None


def traced_ids(p):
    try:
        return [b["id"] for b in _site(p).get("buildings", [])]
    except FileNotFoundError:
        return []


def log(p, who, building, note, before, after, action="save"):
    f = p.path(*LOG)
    f.parent.mkdir(exist_ok=True)
    with open(f, "a") as fh:
        fh.write(json.dumps({"t": now(), "who": who, "action": action, "building": building, "note": note,
                             "before": before, "after": after}, ensure_ascii=False) + "\n")


def history(p, building=None, n=200):
    f = p.path(*LOG)
    if not f.is_file():
        return []
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    if building:
        rows = [r for r in rows if r["building"] == building]
    return rows[-n:]


def snapshot(p):
    """Freeze the current site entries + specs as the 'reconstruction' layer (end of a reconstruction pass)."""
    site = _site(p)
    snap = {"t": now(), "units": site.get("units", "m"), "buildings": {}}
    for e in site.get("buildings", []):
        snap["buildings"][e["id"]] = {"entry": e, "spec": _spec(p, e)}
    R.save(p, "reconstructed.json", snap)
    return {"buildings": len(snap["buildings"])}


def _validate(p, entry, spec):
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    site = _site(p)
    probs = schemas.validate(spec, "building", f"{entry['spec']}: ") + facts.validate(spec, ids, f"{entry['spec']}: ")
    probs += facts.validate({"e": entry}, ids, "site.json entry: ")
    if spec.get("units", "m") != site.get("units", "m"):
        probs.append("building units differ from site.json units")
    if spec.get("id") != entry.get("id"):
        probs.append("spec id differs from site entry id")
    if "interior" in spec or "floor_plans" in spec:
        probs.append("interiors are not part of building specs")
    for k in ("position",):
        if k not in entry:
            probs.append(f"site entry missing {k}")
    return probs


def save_building(p, bid, entry, spec, note="", who="dashboard"):
    if not entry or not spec:
        raise ValueError("site_entry and spec are required")
    if entry.get("id") != bid:
        raise ValueError("site_entry.id must match the URL")
    entry = {**entry, "spec": f"buildings/{bid}.json"}
    spec = {**spec, "id": bid}
    probs = _validate(p, entry, spec)
    if probs:
        raise ValueError("; ".join(probs[:8]))
    site = _site(p)
    old_e = next((e for e in site.get("buildings", []) if e["id"] == bid), None)
    before = {"entry": old_e, "spec": _spec(p, old_e) if old_e else None}
    entry["revision"] = (old_e or {}).get("revision", 0) + 1
    entry["edited"] = {"t": now(), "who": who, "note": str(note)[:500]}
    if old_e:
        site["buildings"] = [entry if e["id"] == bid else e for e in site["buildings"]]
    else:
        site.setdefault("buildings", []).append(entry)
    p.path("buildings").mkdir(exist_ok=True)
    p.path(entry["spec"]).write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    _write_site(p, site)
    log(p, who, bid, note, before, {"entry": entry, "spec": spec})
    return {"saved": bid, "revision": entry["revision"]}


def reset_building(p, bid, who="dashboard"):
    snap = R.load(p, "reconstructed.json") or {"buildings": {}}
    orig = snap["buildings"].get(bid)
    site = _site(p)
    old_e = next((e for e in site.get("buildings", []) if e["id"] == bid), None)
    before = {"entry": old_e, "spec": _spec(p, old_e) if old_e else None}
    if not orig:
        raise FileNotFoundError(f"{bid} is not in the reconstruction snapshot")
    entry = {**orig["entry"], "revision": (old_e or {}).get("revision", 0) + 1}
    site["buildings"] = [entry if e["id"] == bid else e for e in site.get("buildings", [])] if old_e else site.get("buildings", []) + [entry]
    p.path(entry["spec"]).write_text(json.dumps(orig["spec"], indent=1, ensure_ascii=False) + "\n")
    _write_site(p, site)
    log(p, who, bid, "reset to reconstruction", before, orig, action="reset")
    return {"reset": bid}


def remove_building(p, bid, note="", who="dashboard"):
    """Take a building out of site.json (e.g. a spurious or merged candidate). Nothing is deleted: the spec is
    moved to buildings/removed/<id>.r<revision>.json and the full before-state goes into the log."""
    site = _site(p)
    old_e = next((e for e in site.get("buildings", []) if e["id"] == bid), None)
    if not old_e:
        raise FileNotFoundError(f"{bid} is not in site.json")
    spec = _spec(p, old_e)
    if spec is not None:
        keep = p.path("buildings", "removed", f"{bid}.r{old_e.get('revision', 0)}.json")
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
        p.path(old_e["spec"]).unlink()
    site["buildings"] = [e for e in site["buildings"] if e["id"] != bid]
    _write_site(p, site)
    log(p, who, bid, note or "removed", {"entry": old_e, "spec": spec}, None, action="remove")
    return {"removed": bid}


SITE_LAYERS = ("roads", "pools", "water", "landscape", "trees")


def _merge_layers(site, layers):
    """site with each layer's items replaced (same id) or appended; other items are kept.
    An item {"id": X, "remove": true} takes X out of the layer (the before-state stays in the log)."""
    out = json.loads(json.dumps(site))
    for key, items in layers.items():
        if key not in SITE_LAYERS:
            raise ValueError(f"site_layers: unknown layer {key} (one of {', '.join(SITE_LAYERS)})")
        cur = out.setdefault(key, [])
        for it in items:
            cur[:] = [x for x in cur if x.get("id") != it.get("id")] + ([] if it.get("remove") is True else [it])
    return out


def _layer_problems(p, site):
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    lay = {k: site.get(k, []) for k in SITE_LAYERS}
    return schemas.validate(site, "site", "site.json: ") + facts.validate(lay, ids, "site.json layers: ")


def save_site_layers(p, layers, note="", who="dashboard"):
    """Add or replace site-level context elements (roads, pools, water, landscape, trees) by id.
    Validated against the site schema and the provenance rules, then logged per layer ("site:<layer>")."""
    site = _site(p)
    new = _merge_layers(site, layers)
    probs = _layer_problems(p, new)
    if probs:
        raise ValueError("; ".join(probs[:8]))
    _write_site(p, new)
    for key in layers:
        log(p, who, f"site:{key}", note, site.get(key, []), new[key], action="layers")
    return {key: [("-" if it.get("remove") is True else "") + it["id"] for it in items] for key, items in layers.items()}


def set_site_status(p, target, status, note, who="cli"):
    """Change the status of one site-level fact without touching its value, e.g. a downgrade after review.
    target: "boundary" or "<layer>:<item id>.<field>" (e.g. "water:SEA.outline"). Validated with the provenance
    rules (confirmed/measured still need a manifest source) and logged as action "status"."""
    if status not in facts.RANK:
        raise ValueError(f"status must be one of {', '.join(facts.RANK)}")
    if not str(note or "").strip():
        raise ValueError("a note (why) is required")
    site = _site(p)
    new = json.loads(json.dumps(site))
    if target == "boundary":
        fact, key = new["boundary"], "site:boundary"
    else:
        try:
            layer, rest = target.split(":", 1)
            iid, field = rest.rsplit(".", 1)
            fact = next(x for x in new.get(layer, []) if x.get("id") == iid)[field]
        except (ValueError, StopIteration, KeyError):
            raise ValueError(f"unknown target {target} (boundary or <layer>:<id>.<field>)")
        key = f"site:{layer}"
    if not (isinstance(fact, dict) and "status" in fact):
        raise ValueError(f"{target} is not a fact")
    old = fact["status"]
    fact["status"] = status
    fact["status_change"] = {"t": now(), "from": old, "note": str(note)[:300]}
    probs = schemas.validate(new, "site", "site.json: ") + _layer_problems(p, new)
    if target == "boundary":
        ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
        probs += facts.validate({"boundary": new["boundary"]}, ids, "site.json: ")
    if probs:
        raise ValueError("; ".join(probs[:8]))
    _write_site(p, new)
    log(p, who, key, note, {"target": target, "status": old}, {"target": target, "status": status}, action="status")
    return {"target": target, "from": old, "to": status}


def apply_trace(p, trace, who="reconstruction"):
    """Apply a trace file: {"note", "remove": [ids], "groups": [...], "buildings": [{"site_entry", "spec", "note"}],
    "site_layers": {"roads"|"pools"|"water"|"landscape"|"trees": [items]}}.
    Each building goes through save_building (validated, logged); removals through remove_building; site layers
    through save_site_layers (items replaced by id). Everything is validated before anything is written,
    so a bad trace changes nothing."""
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    probs = []
    if trace.get("site_layers"):
        try:
            probs += _layer_problems(p, _merge_layers(_site(p), trace["site_layers"]))
        except ValueError as e:
            probs.append(str(e))
    for b in trace.get("buildings", []):
        e, sp = b["site_entry"], {**b["spec"], "id": b["site_entry"]["id"]}
        probs += _validate(p, {**e, "spec": f"buildings/{e['id']}.json"}, sp)
    have = set(traced_ids(p))
    probs += [f"remove: {r} is not in site.json" for r in trace.get("remove", []) if r not in have]
    if probs:
        raise ValueError("; ".join(probs[:12]))
    for r in trace.get("remove", []):
        remove_building(p, r, trace.get("note", "") + " (removed: merged into a traced building or not a building)", who)
    out = []
    for b in trace.get("buildings", []):
        out.append(save_building(p, b["site_entry"]["id"], b["site_entry"], b["spec"], b.get("note") or trace.get("note", ""), who)["saved"])
    if "groups" in trace:
        site = _site(p)
        site["groups"] = trace["groups"]
        _write_site(p, site)
    layers = save_site_layers(p, trace["site_layers"], trace.get("note", ""), who) if trace.get("site_layers") else {}
    return {"saved": out, "removed": trace.get("remove", []), "site_layers": layers}


def weakest(spec, entry):
    """Weakest status of every fact a building is made from (its overall status)."""
    sts = [f["status"] for _, f in facts.walk(spec)] + [f["status"] for _, f in facts.walk({k: v for k, v in entry.items() if k != "edited"})]
    return min(sts, key=facts.RANK.get) if sts else "placeholder"


def version(p):
    """Short token that changes whenever site.json or any building spec changes (viewer live-update polling)."""
    h = hashlib.sha1()
    for f in [p.path("site.json")] + sorted(p.path("buildings").glob("*.json")) if p.path("buildings").is_dir() else [p.path("site.json")]:
        try:
            h.update(f.name.encode() + f.read_bytes())
        except FileNotFoundError:
            pass
    return h.hexdigest()[:16]


CAMERA_FIELDS = ("name", "width", "height", "K", "R", "t", "image", "image_scale", "source", "kind",
                 "view_azimuth_deg", "view_elevation_deg", "view_group", "centre")


def viewer_data(p):
    """What the interactive viewer needs besides the GLB: every building's facts and world masses (so edits show
    without a rebuild), groups, units/calibration, the registered source cameras (footage comparison) and the
    orthophoto. Works for metre projects too (cameras/ortho are then simply absent)."""
    site = _site(p)
    out = []
    for e in site.get("buildings", []):
        spec = _spec(p, e)
        if not spec:
            continue
        out.append({"id": e["id"], "name": e.get("name") or spec.get("name"), "name_status": e.get("name_status"),
                    "group": e.get("group", ""), "completeness": spec.get("completeness", "partial"),
                    "status": weakest(spec, e), "revision": e.get("revision", 0), "edited": e.get("edited"),
                    "description": (spec.get("evidence") or {}).get("method", ""),
                    "entry": e, "spec": spec, "masses": R.world_masses(e, spec)})
    cams = (R.load(p, "cameras.json") or {}).get("cameras", [])
    cal = calibration.get(p)
    return {"project": {"slug": p.slug, "name": p.config.get("name", p.slug), "status": p.config.get("status")},
            "units": site.get("units", "m"), "describe": calibration.describe(p),
            "metres_per_unit": cal.get("metres_per_unit") if cal.get("status") == "calibrated" else None,
            "groups": site.get("groups", []), "buildings": out, "version": version(p),
            "cameras": [{k: c[k] for k in CAMERA_FIELDS if k in c} for c in cams],
            "ortho": R.load(p, "ortho.json"), "architecture": _architecture(p)}


def _architecture(p):
    """Reference-detail skins for the viewer (separate from the verified massing; see core/architecture.py)."""
    from . import architecture
    return {k: v for k, v in architecture.load(p).items() if v}


def editor_data(p):
    """Everything the geometry editor needs in one response."""
    site = _site(p)
    corrected = []
    for e in site.get("buildings", []):
        spec = _spec(p, e)
        corrected.append({"entry": e, "spec": spec, "masses": R.world_masses(e, spec) if spec else []})
    snap = R.load(p, "reconstructed.json") or {"buildings": {}}
    recon = []
    for bid, b in snap["buildings"].items():
        if b.get("spec"):
            recon.append({"id": bid, "masses": R.world_masses(b["entry"], b["spec"])})
    cams = R.load(p, "cameras.json") or {"cameras": []}
    return {"units": site.get("units", "m"), "describe": calibration.describe(p), "calibration": calibration.get(p),
            "site_frame": R.load(p, "site_frame.json"), "ortho": R.load(p, "ortho.json"),
            "cameras": cams["cameras"], "points": (R.load(p, "points.json") or {}).get("points", []),
            "candidates": (R.load(p, "detected.json") or {}).get("buildings", []),
            "reconstruction": recon, "corrected": corrected, "groups": site.get("groups", []),
            "history": history(p, n=100)}


def seed_from_candidates(p, ids=None, source=None):
    """Create estimated single-mass buildings from raw candidates (detected.json) that have no building yet.
    Returns the ids created. Heights/footprints are `estimated` (sparse points) until checked against frames."""
    det = R.load(p, "detected.json")
    if not det:
        raise FileNotFoundError("no detected.json (run detect)")
    site = _site(p)
    have = {e.get("origin", {}).get("candidate") for e in site.get("buildings", []) if isinstance(e.get("origin"), dict)}
    made = []
    src = source or next((c["source"].split("#")[0] for c in (R.load(p, "cameras.json") or {}).get("cameras", []) if c["kind"] == "video_frame"), None)
    for c in det["buildings"]:
        if (ids and c["id"] not in ids) or c["id"] in have:
            continue
        bid = "B" + c["id"][1:]
        w, h = c["size"]
        fp = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]
        note = f"from SfM point cluster {c['id']} ({c['points']} points)"
        entry = {"id": bid, "spec": f"buildings/{bid}.json", "origin": {"candidate": c["id"], "method": "auto-detected"},
                 "position": {"value": c["centre"], "status": "estimated", "source": src, "note": note},
                 "rotation_deg": {"value": c["angle_deg"], "status": "estimated", "source": src, "note": note}}
        spec = {"id": bid, "units": site.get("units", "m"), "completeness": "partial",
                "evidence": {"candidate": c["id"], "points": c["points"], "height_points": c["height_points"]},
                "masses": [{"id": "M1", "role": "mass",
                            "footprint": {"value": [[round(x, 1), round(y, 1)] for x, y in fp], "status": "estimated", "source": src, "note": note},
                            "height": {"value": c["height"], "status": "estimated", "source": src, "note": "97th percentile of cluster point heights"}}]}
        p.path("buildings").mkdir(exist_ok=True)
        p.path(entry["spec"]).write_text(json.dumps(spec, indent=1) + "\n")
        site.setdefault("buildings", []).append(entry)
        log(p, "seed", bid, f"seeded from candidate {c['id']}", None, {"entry": entry, "spec": spec}, action="seed")
        made.append(bid)
    _write_site(p, site)
    return made


def seed_ground(p, source=None):
    """Ground (largest land outline) and sea (table rectangle) from landcover.json into site.json, as measured
    facts from the orthophoto of the source video (tolerance from the segmentation). Returns what was set."""
    lc = R.load(p, "landcover.json")
    if not lc or not lc["land"]:
        raise FileNotFoundError("no landcover.json land outline (run detect)")
    src = source or next((c["source"].split("#")[0] for c in (R.load(p, "cameras.json") or {}).get("cameras", []) if c["kind"] == "video_frame"), None)
    site = _site(p)
    before = {k: site.get(k) for k in ("boundary", "water")}
    note = "land outline traced from the orthophoto (painted water segmented by colour); " + lc["note"]
    site["boundary"] = {"value": lc["land"][0]["outline"], "status": "measured", "source": src, "tolerance": lc["tolerance_u"], "note": note}
    site["water"] = [{"id": "SEA", "kind": "water", "outline": {"value": lc["table_rect"], "status": "measured", "source": src,
                                                               "tolerance": lc["tolerance_u"], "note": "painted water of the model table (base-plane extent)"}}]
    _write_site(p, site)
    log(p, "seed", "site", "ground and sea from landcover.json", before, {k: site.get(k) for k in ("boundary", "water")}, action="seed")
    return {"boundary_vertices": len(site["boundary"]["value"]), "other_land_parts": len(lc["land"]) - 1}


# ---------------------------------------------------------------- checkpoints
CHECKPOINT_FILES = ["site.json", "project.json", "buildings/*.json", "export/site.glb", "export/validation.json",
                    "models/reconstruction/reconstructed.json", "models/reconstruction/trace_*.json", "models/qa_report.json",
                    "models/build_stats.json", "docs/geometry_log.jsonl", "docs/buildings_report.md", "docs/buildings_report.json",
                    "docs/provenance.md", "docs/reconstruction_notes.md", "docs/open_questions.md", "docs/accuracy_notes.md"]


def checkpoint(p, name, note=""):
    """Copy the current geometry, model, original reconstruction, change log and reports to checkpoints/<name>/
    with a sha256 manifest. Never overwrites an existing checkpoint; changes nothing else."""
    import re
    import shutil
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name or ""):
        raise ValueError("checkpoint name: letters, digits, . _ - only")
    dst = p.path("checkpoints", name)
    if dst.exists():
        raise FileExistsError(f"checkpoint {name} exists (checkpoints are never overwritten)")
    files = {}
    for pat in CHECKPOINT_FILES:
        for f in sorted(p.root.glob(pat)):
            if f.is_file():
                files[f.relative_to(p.root).as_posix()] = f
    if "export/site.glb" not in files:
        raise FileNotFoundError("no export/site.glb (run build + export first)")
    man = {"name": name, "t": now(), "note": note, "units": calibration.describe(p), "version": version(p),
           "restore": "copy site.json and buildings/ back (or apply them as a trace), then run build and export; "
                      "the original reconstruction snapshot is models/reconstruction/reconstructed.json", "files": {}}
    for rel, f in files.items():
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out)
        man["files"][rel] = {"bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
    (dst / "CHECKPOINT.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return {"checkpoint": f"checkpoints/{name}", "files": len(man["files"]), "version": man["version"]}


def checkpoints(p):
    """List checkpoints and verify every file against its manifest."""
    out = []
    base = p.path("checkpoints")
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        mf = d / "CHECKPOINT.json"
        if not mf.is_file():
            continue
        man = json.loads(mf.read_text())
        bad = [r for r, v in man["files"].items()
               if not (d / r).is_file() or hashlib.sha256((d / r).read_bytes()).hexdigest() != v["sha256"]]
        out.append({"name": man["name"], "t": man["t"], "files": len(man["files"]), "intact": not bad, "bad": bad, "note": man.get("note", "")})
    return out
