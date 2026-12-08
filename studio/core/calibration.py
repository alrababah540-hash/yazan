"""Scale calibration: from relative model units to real-world metres.

A project reconstructed from photos/video of a physical model has no real scale. Its geometry is
kept in MODEL UNITS ("u", site.json "units": "model_units"), defined by the reconstruction's site
frame (models/reconstruction/site_frame.json: the table's long side = SITE_FRAME_LONG_SIDE u).
Proportions and positions are exact relative to each other; sizes in metres are unknown.

Calibration needs a known physical length and the model's scale:
    metres_per_unit = model_length_m * scale_denominator / length_in_model_units
e.g. a 1:500 model whose table long side measures 240 cm, spanning 1000 u ->
    2.40 m * 500 / 1000 u = 1.2 m per u.

Calibration is stored in project.json["calibration"]. It never rewrites the geometry files:
the build stage multiplies length values by metres_per_unit (only when calibrated), so the
reconstruction in model units stays the record, and a calibration can be corrected later.
"""
import copy
import re

from .project import now

SITE_FRAME_LONG_SIDE = 1000.0     # model units along the reconstructed table's long side

# Keys whose fact values are lengths (scaled by metres_per_unit); everything else (floors, degrees,
# ratios, ids) is unitless and left alone.
LENGTH_KEYS = {"footprint", "position", "height", "floor_height", "ground_level", "boundary", "outline", "centerline",
               "width", "depth", "points", "base", "slab_thickness", "slab_projection", "offset", "bay_width",
               "spandrel_height", "mullion", "glass_recess", "balustrade_height", "parapet_height", "plant_screen"}


def blank():
    return {"status": "uncalibrated", "model_scale": None, "reference": None, "metres_per_unit": None, "history": []}


def get(p):
    return {**blank(), **(p.config.get("calibration") or {})}


def units(p):
    import json
    try:
        return json.loads(p.path("site.json").read_text()).get("units", "m")
    except FileNotFoundError:
        return "m"


def is_calibrated(p):
    return units(p) == "m" or get(p)["status"] == "calibrated"


def parse_scale(s):
    """'1:500' / '1/500' / 500 -> 500.0"""
    if isinstance(s, (int, float)):
        d = float(s)
    else:
        m = re.fullmatch(r"\s*1\s*[:/]\s*([0-9]+(?:\.[0-9]+)?)\s*", str(s or ""))
        if not m:
            raise ValueError(f"model scale must look like 1:500, got {s!r}")
        d = float(m.group(1))
    if not 1 <= d <= 100000:
        raise ValueError("model scale denominator out of range")
    return d


def compute(model_scale, physical_length_cm, model_units_length):
    d = parse_scale(model_scale)
    L, u = float(physical_length_cm), float(model_units_length)
    if L <= 0 or u <= 0:
        raise ValueError("lengths must be positive")
    return L / 100.0 * d / u


def set_calibration(p, model_scale=None, physical_length_cm=None, reference="table_long_side", model_units_length=None,
                    source_note="", clear=False):
    """Store a calibration (or clear it). Returns the new calibration dict. Every change is kept in history."""
    cfg = p.config
    cal = {**blank(), **(cfg.get("calibration") or {})}
    entry = {"t": now()}
    if clear:
        cal.update(status="uncalibrated", reference=None, metres_per_unit=None)
        entry["action"] = "cleared"
    else:
        if model_units_length is None:
            if reference == "table_long_side":
                model_units_length = SITE_FRAME_LONG_SIDE
            else:
                raise ValueError("model_units_length is required for a custom reference")
        mpu = compute(model_scale, physical_length_cm, model_units_length)
        cal.update(status="calibrated", model_scale=f"1:{parse_scale(model_scale):g}", metres_per_unit=round(mpu, 6),
                   reference={"kind": reference, "physical_length_cm": float(physical_length_cm),
                              "model_units_length": float(model_units_length), "source_note": str(source_note)[:500]})
        entry.update(action="calibrated", metres_per_unit=cal["metres_per_unit"], reference=cal["reference"], model_scale=cal["model_scale"])
        cfg["model_scale"] = cal["model_scale"]
    cal["history"] = (cal.get("history") or []) + [entry]
    cfg["calibration"] = cal
    p.save_config(cfg)
    return cal


def scale_spec(obj, f):
    """Deep copy of a site/building spec with every length fact multiplied by f."""
    def mul(v):
        if isinstance(v, list):
            return [mul(x) for x in v]
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return v * f
        return v

    def walk(node, key=None):
        if isinstance(node, dict):
            if "value" in node and "status" in node:
                if key in LENGTH_KEYS:
                    node["value"] = mul(node["value"])
                    if isinstance(node.get("tolerance"), (int, float)):   # spec units (u) -> metres
                        node["tolerance_m"] = node.pop("tolerance") * f
                return
            for k, v in node.items():
                walk(v, k)
        elif isinstance(node, list):
            for x in node:
                walk(x, key)

    out = copy.deepcopy(obj)
    walk(out)
    if out.get("units") == "model_units":
        out["units"] = "m"
    return out


def describe(p):
    """One-line human statement of the units, for reports and the UI."""
    if units(p) == "m":
        return "site-local metres"
    c = get(p)
    if c["status"] == "calibrated":
        return f"model units, calibrated: 1 u = {c['metres_per_unit']:g} m (model {c['model_scale']}, reference {c['reference']['kind']})"
    return "model units (u), UNCALIBRATED: relative sizes and positions only, no real-world metres"
