"""Architecture layer: reference-based facade detail ("skins") that dresses the verified massing.

Files: projects/<slug>/architecture/<building id>.json (schema: studio/schema/architecture.schema.json).
Rules (enforced by validate(), used by `studio check`):
  - a skin never changes geometry: it only follows the masses of buildings/<id>.json (positions, heights,
    twist, taper come from there); the verified GLB (export/site.glb) never contains skins;
  - class "reference" (supported by project references) or "estimated" (estimated from references); there is no
    AI class here: AI-generated enhancement stays in labelled presentation outputs outside the project model;
  - every fact inside a skin is `estimated` or `conceptual` (never confirmed/measured) and every fact and every
    skin cites sources that exist in sources/manifest.json.
Element types (params are facts unless noted):
  grid   window grid on the mass sides: row_pitch, col_pitch (units), frame_color, window_color, window_ratio (0..1)
  tiles  coloured tile screens: row_pitch, col_pitch, palette (list of colours), seed (plain int)
  bands  horizontal floor slabs/balcony edges: pitch, depth, thickness, color, glazing_color, start (above mass base)
"""
import json

from . import facts, schemas
from .sources import Sources

ALLOWED = ("estimated", "conceptual")
ELEMENT_PARAMS = {"grid": ("row_pitch", "col_pitch", "frame_color", "window_color"),
                  "tiles": ("row_pitch", "col_pitch", "palette"),
                  "bands": ("pitch", "depth", "thickness", "color")}


def files(p):
    d = p.path("architecture")
    return sorted(d.glob("*.json")) if d.is_dir() else []


def load(p):
    """{building id: architecture doc} for every file that parses."""
    out = {}
    for f in files(p):
        try:
            doc = json.loads(f.read_text())
            out[doc.get("building", f.stem)] = doc
        except ValueError:
            out[f.stem] = None
    return out


def validate(p, site=None):
    """Problems with the architecture layer (empty when valid)."""
    site = site or json.loads(p.path("site.json").read_text())
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    entries = {b["id"]: b for b in site.get("buildings", [])}
    probs = []
    for f in files(p):
        where = f"architecture/{f.name}: "
        try:
            doc = json.loads(f.read_text())
        except ValueError as e:
            probs.append(f"{where}not JSON ({e})")
            continue
        probs += schemas.validate(doc, "architecture", where)
        bid = doc.get("building")
        if bid != f.stem:
            probs.append(f"{where}building {bid!r} must match the file name")
        if bid not in entries:
            probs.append(f"{where}building {bid!r} is not in site.json")
            continue
        if doc.get("units") != site.get("units", "m"):
            probs.append(f"{where}units differ from site.json")
        try:
            spec = json.loads(p.path(entries[bid]["spec"]).read_text())
        except (FileNotFoundError, KeyError):
            spec = {}
        mass_ids = {m.get("id") for m in spec.get("masses", [])}
        probs += facts.validate(doc, ids, where)
        for path, fct in facts.walk(doc):
            if fct.get("status") not in ALLOWED:
                probs.append(f"{where}{path}: status {fct.get('status')!r} not allowed in the architecture layer ({'/'.join(ALLOWED)} only)")
            if not fct.get("source"):
                probs.append(f"{where}{path}: every architecture fact needs a source")
        for s in doc.get("skins", []):
            sw = f"{where}skin {s.get('id')}: "
            if "ai" in str(s.get("class", "")).lower():
                probs.append(f"{sw}AI-generated enhancement is not allowed in the project model")
            for m in s.get("masses", []):
                if m != "*" and m not in mass_ids:
                    probs.append(f"{sw}mass {m!r} not in {entries[bid]['spec']}")
            for src in s.get("sources", []):
                if src.split("#")[0] not in ids:
                    probs.append(f"{sw}source {src!r} is not in sources/manifest.json")
            for k in ELEMENT_PARAMS.get(s.get("element"), ()):
                if k not in s.get("params", {}):
                    probs.append(f"{sw}{s.get('element')} needs params.{k}")
    return probs


def summary(p):
    docs = load(p)
    out = {"buildings": len(docs), "skins": 0, "by_class": {"reference": 0, "estimated": 0},
           "facts_by_status": {s: 0 for s in facts.STATUSES}}
    for d in docs.values():
        for s in (d or {}).get("skins", []):
            out["skins"] += 1
            out["by_class"][s.get("class")] = out["by_class"].get(s.get("class"), 0) + 1
        for k, v in facts.summary(d or {}).items():
            out["facts_by_status"][k] += v
    return out
