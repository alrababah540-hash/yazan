"""JSON-Schema validation of project.json, site.json and building specs (studio/schema/*.schema.json)."""
import json

from .project import STUDIO

SCHEMA_DIR = STUDIO / "schema"


def _validator(name):
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        return None
    reg = Registry()
    for f in SCHEMA_DIR.glob("*.schema.json"):
        s = json.loads(f.read_text())
        reg = reg.with_resource(s["$id"], Resource.from_contents(s, default_specification=__import__("referencing.jsonschema").jsonschema.DRAFT202012))
    return Draft202012Validator(json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text()), registry=reg)


def validate(doc, name, where=""):
    """List of problems (empty when valid). Skips silently if jsonschema is not installed."""
    v = _validator(name)
    if v is None:
        return []
    out = []
    for e in sorted(v.iter_errors(doc), key=lambda e: list(e.absolute_path)):
        path = "/".join(str(x) for x in e.absolute_path) or "(root)"
        out.append(f"{where}{path}: {e.message[:200]}")
    return out
