"""Optimise models/site.raw.glb for the web and validate it.

gltf-transform (tools/gltf): dedup -> weld -> prune (extras kept; verified) -> meshopt (EXT_meshopt_compression).
Blender's own Draco/meshopt/KTX2 options are unusable here: the bpy wheel lacks the bridge libraries
and ignores them silently (docs/blender/capability_audit.md).
Checks: Khronos glTF-Validator (0 errors required) and that every node's provenance extras survived.
Writes export/site.glb and export/validation.json.
"""
import json
import struct
import subprocess
import tempfile
from pathlib import Path

from ..core.project import REPO

TITLE = "Optimise + validate GLB for the web"
REQUIRES = ["build"]
GT = REPO / "tools" / "gltf" / "node_modules" / ".bin" / "gltf-transform"
VALIDATE = REPO / "tools" / "gltf" / "validate.mjs"


def available(p):
    if not GT.exists():
        return False, "gltf-transform missing (cd tools/gltf && npm ci)"
    if not p.path("models", "site.raw.glb").is_file():
        return False, "no models/site.raw.glb yet (run build)"
    return True, ""


def glb_json(path):
    raw = Path(path).read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + n])


def _sh(*cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{Path(str(cmd[0])).name} {cmd[1]} failed: {(r.stderr or r.stdout)[-800:]}")
    return r.stdout


def run(p, progress):
    src = p.path("models", "site.raw.glb")
    out = p.path("export", "site.glb")
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        a, b, c = Path(t, "a.glb"), Path(t, "b.glb"), Path(t, "c.glb")
        progress(0.1, "dedup")
        _sh(GT, "dedup", src, a)
        progress(0.3, "weld")
        _sh(GT, "weld", a, b)
        progress(0.5, "prune")
        _sh(GT, "prune", b, c, "--keep-leaves", "true")   # node extras are kept by default; verified below
        progress(0.7, "meshopt")
        _sh(GT, "meshopt", c, out, "--level", "medium")
    progress(0.85, "validate")
    r = subprocess.run(["node", str(VALIDATE), str(out)], capture_output=True, text=True)
    val = json.loads(r.stdout.strip().splitlines()[-1])
    before, after = glb_json(src), glb_json(out)
    def prov(js):
        return sorted(n["name"] for n in js.get("nodes", []) if "provenance_status" in n.get("extras", {}))
    lost = sorted(set(prov(before)) - set(prov(after)))
    report = {"input": "models/site.raw.glb", "output": "export/site.glb", "input_bytes": src.stat().st_size,
              "output_bytes": out.stat().st_size, "validator": val, "nodes_with_provenance": len(prov(after)),
              "provenance_lost_on_nodes": lost}
    p.path("export", "validation.json").write_text(json.dumps(report, indent=1))
    if val["errors"]:
        raise RuntimeError(f"glTF validator: {val['errors']} errors: {val['messages']}")
    if lost:
        raise RuntimeError(f"provenance extras lost on {len(lost)} nodes: {lost[:5]}")
    return {k: report[k] for k in ("input_bytes", "output_bytes", "nodes_with_provenance")} | {
        "validator_errors": val["errors"], "validator_warnings": val["warnings"], "extensions": val["extensionsUsed"],
        "draw_calls": val["drawCalls"], "tris": val["tris"], "outputs": ["export/site.glb", "export/validation.json"]}
