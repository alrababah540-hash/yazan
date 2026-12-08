"""Build the site + buildings in Blender from site.json and buildings/*.json.

1. check_specs: every number must be a provenance fact; sources cited must exist in sources/manifest.json.
2. Blender (headless, bpy): studio/blender/build_site.py -> models/site.blend, models/site.raw.glb
3. QA gate: blender-asset-qa qa_check (profile render) -> models/qa_report.json (errors are reported, not hidden)
4. docs/provenance.md: every fact, grouped by status
"""
import json
import shutil
import subprocess
import sys

from ..core import facts, schemas
from ..core.project import REPO
from ..core.sources import Sources

TITLE = "Build site and buildings in Blender"
REQUIRES = []
RUNNER = REPO / ".claude" / "skills" / "blender-core" / "scripts" / "run_in_blender.py"
QA = REPO / ".claude" / "skills" / "blender-asset-qa" / "scripts" / "qa_check.py"


def _site(p):
    return json.loads(p.path("site.json").read_text())


def available(p):
    if not shutil.which("blender"):
        return False, "blender not installed (bash tools/blender/setup.sh)"
    s = _site(p)
    if not (s.get("buildings") or s.get("boundary")):
        return False, "site.json has no boundary and no buildings yet"
    return True, ""


def check_specs(p):
    site = _site(p)
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    probs = schemas.validate(site, "site", "site.json: ") + facts.validate(site, ids, "site.json: ")
    buildings = []
    for b in site.get("buildings", []):
        for key in ("id", "spec", "position"):
            if key not in b:
                probs.append(f"site.json: building entry missing '{key}'")
        try:
            spec = json.loads(p.path(b.get("spec", "?")).read_text())
        except FileNotFoundError:
            probs.append(f"site.json: building {b.get('id')} spec {b.get('spec')} not found")
            continue
        if spec.get("id") != b.get("id"):
            probs.append(f"{b['spec']}: id {spec.get('id')!r} != site.json id {b.get('id')!r}")
        if "interior" in spec or "floor_plans" in spec:
            probs.append(f"{b['spec']}: interiors are not built from building specs (see interiors/README.md)")
        probs += schemas.validate(spec, "building", f"{b['spec']}: ") + facts.validate(spec, ids, f"{b['spec']}: ")
        buildings.append(spec)
    summ = facts.summary(site)
    for spec in buildings:
        for k, v in facts.summary(spec).items():
            summ[k] += v
    return {"problems": probs, "facts_by_status": summ, "buildings": len(buildings)}


def run(p, progress):
    progress(0.05, "checking specs")
    chk = check_specs(p)
    if chk["problems"]:
        raise ValueError("spec problems:\n" + "\n".join(chk["problems"][:20]))
    progress(0.15, "building in Blender")
    r = subprocess.run([sys.executable, str(RUNNER), str(REPO / "studio" / "blender" / "build_site.py"), "--", str(p.root)],
                       capture_output=True, text=True, timeout=3600)
    try:
        stats = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        raise RuntimeError(f"Blender build failed: {(r.stdout + r.stderr)[-1500:]}")
    if not stats.get("ok", False) or "log_tail" in stats:
        raise RuntimeError(f"Blender build failed: {json.dumps(stats)[:1500]}")
    progress(0.7, "QA gate (blender-asset-qa)")
    q = subprocess.run([sys.executable, str(RUNNER), "--blend", str(p.path("models", "site.blend")), str(QA), "--", "--profile", "render"],
                       capture_output=True, text=True, timeout=1800)
    try:
        qa = json.loads(q.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        qa = {"pass": False, "errors": [f"qa_check did not run: {(q.stdout + q.stderr)[-500:]}"], "warnings": []}
    p.path("models", "qa_report.json").write_text(json.dumps(qa, indent=1))
    progress(0.9, "provenance report")
    site = _site(p)
    specs = [json.loads(p.path(b["spec"]).read_text()) for b in site.get("buildings", [])]
    ids = {f["path"][len("sources/"):] for f in Sources(p).files()}
    p.path("docs", "provenance.md").write_text(facts.report_markdown(p, site, specs, ids))
    return {"objects": stats["objects"], "tris_excl_trees": stats["tris_excl_trees"], "glb_bytes": stats["glb_bytes"],
            "buildings": {k: {"tris": v["tris"], "top_m": v["top_m"]} for k, v in stats["buildings"].items()},
            "facts_by_status": chk["facts_by_status"], "qa_pass": qa.get("pass"), "qa_errors": len(qa.get("errors", [])),
            "qa_warnings": len(qa.get("warnings", [])), "outputs": ["models/site.blend", "models/site.raw.glb", "models/qa_report.json", "docs/provenance.md"]}
