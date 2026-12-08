"""Static web viewer bundle: the interactive viewer as plain files that run from any static web host.

Writes export/web/ (git-ignored; rebuild with `studio run <slug> webviewer`):
    index.html            the viewer page, with window.STUDIO_STATIC pointing at the files below
    index.cdn.html        the same page loading three.js from jsDelivr instead of vendor/ (pinned version) and the
                          model from export/site.gltf.json (the GLB as glTF JSON), for hosts that serve neither
    viewer.js ...         the viewer modules (studio/viewer + studio/web/massing.js), unchanged except import paths
    vendor/three/...      only the three.js files the viewer imports (resolved by following the imports)
    export/site.glb       the optimised model
    data/viewer-data.json geometry.viewer_data(): facts, statuses, groups, registered cameras, orthophoto
    scenes/walkthrough.json, renders/ortho.jpg, renders/views/*.jpg (footage frames for the comparison mode)
The bundle is a read-only snapshot: no live link, no editor, no polling. Its header badge says "Snapshot".
"""
import base64
import json
import re
import shutil
import struct

from ..core import geometry
from ..core.project import REPO, STUDIO

TITLE = "Static web viewer bundle (export/web, runs from any static host)"
REQUIRES = ["export"]
THREE = REPO / "node_modules" / "three"
VIEWER_FILES = ["viewer.js", "viewer.css", "nav.js", "footage.js", "skins.js"]
_IMPORT = re.compile(r"""(?:from|import)\s*\(?\s*['"]([^'"]+)['"]""")      # static and dynamic imports


def available(p):
    if not (THREE / "build" / "three.module.js").is_file():
        return False, "three.js missing (npm ci at the repository root)"
    if not p.path("export", "site.glb").is_file():
        return False, "no export/site.glb yet (run export)"
    return True, ""


def _vendor(out, entry_files):
    """Copy three.module.js plus every addon file reachable from the viewer's imports."""
    todo, seen = [], set()
    for f in entry_files:
        for spec in _IMPORT.findall(f.read_text()):
            if spec.startswith("three/addons/"):
                todo.append(THREE / "examples" / "jsm" / spec[len("three/addons/"):])
    copy = [THREE / "build" / "three.module.js"]
    while todo:
        f = todo.pop().resolve()
        if f in seen:
            continue
        seen.add(f)
        if THREE.resolve() not in f.parents or not f.is_file():
            raise FileNotFoundError(f"three.js import not found: {f}")
        copy.append(f)
        for spec in _IMPORT.findall(f.read_text()):
            if spec.startswith("."):
                todo.append(f.parent / spec)
    for f in copy:
        dst = out / "vendor" / "three" / f.resolve().relative_to(THREE.resolve())
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
    return len(copy)


def glb_to_gltf_json(glb_bytes):
    """GLB -> glTF 2.0 JSON with the binary chunk embedded as a base64 data URI (same scene, same extras).
    For static hosts that serve .json but not .glb; GLTFLoader reads both."""
    magic, version, _ = struct.unpack_from("<4sII", glb_bytes, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError("not a glTF 2.0 binary")
    off, doc, binary = 12, None, b""
    while off < len(glb_bytes):
        n, kind = struct.unpack_from("<II", glb_bytes, off)
        chunk = glb_bytes[off + 8:off + 8 + n]
        if kind == 0x4E4F534A:
            doc = json.loads(chunk.decode("utf-8").rstrip(" \x00"))
        elif kind == 0x004E4942:
            binary = chunk
        off += 8 + n
    if doc is None:
        raise ValueError("GLB without a JSON chunk")
    if doc.get("buffers"):
        if "uri" in doc["buffers"][0]:
            raise ValueError("GLB buffer 0 already has a uri")
        doc["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(binary).decode()
    return json.dumps(doc, separators=(",", ":"))


def _attr(t):
    return str(t).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def run(p, progress):
    out = p.path("export", "web")
    if out.exists():
        shutil.rmtree(out)                       # machine-generated; rebuilt every run
    out.mkdir(parents=True)
    progress(0.1, "viewer files")
    src = STUDIO / "viewer"
    for name in VIEWER_FILES:
        txt = (src / name).read_text().replace("'../web/massing.js'", "'./massing.js'")
        (out / name).write_text(txt)
    shutil.copy2(STUDIO / "web" / "massing.js", out / "massing.js")
    n_vendor = _vendor(out, [out / n for n in VIEWER_FILES if n.endswith(".js")] + [out / "massing.js"])

    progress(0.3, "model and data")
    data = geometry.viewer_data(p)
    (out / "export").mkdir()
    shutil.copy2(p.path("export", "site.glb"), out / "export" / "site.glb")
    (out / "export" / "site.gltf.json").write_text(glb_to_gltf_json(p.path("export", "site.glb").read_bytes()))
    files = []
    if data.get("ortho") and data["ortho"].get("image"):
        files.append(data["ortho"]["image"])
    files += [c["image"] for c in data.get("cameras") or [] if c.get("image")]
    if p.path("scenes", "walkthrough.json").is_file():
        files.append("scenes/walkthrough.json")
    missing = []
    for rel in files:
        s = p.path(rel)
        if not s.is_file():
            missing.append(rel)
            continue
        d = out / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
    if missing:                                    # cameras without an image cannot be compared; drop them, say so
        data["cameras"] = [c for c in data.get("cameras") or [] if c.get("image") not in missing]
        if data.get("ortho") and data["ortho"].get("image") in missing:
            data["ortho"] = None
    (out / "data").mkdir()
    (out / "data" / "viewer-data.json").write_text(json.dumps(data))

    progress(0.8, "index.html")
    static = {"glb": "export/site.glb", "data": "data/viewer-data.json", "base": "./", "slug": p.slug, "links": []}
    html = (src / "index.html").read_text()
    html = html.replace('"/node_modules/three/build/three.module.js"', '"./vendor/three/build/three.module.js"')
    html = html.replace('"/node_modules/three/examples/jsm/"', '"./vendor/three/examples/jsm/"')
    html = html.replace('<script type="module" src="viewer.js"></script>',
                        f'<script>window.STUDIO_STATIC = {json.dumps(static)};</script>\n<script type="module" src="viewer.js"></script>')
    name = (data.get("project") or {}).get("name") or p.slug
    search = (f"Interactive 3D massing viewer of {name}: orbit, walk at eye level or fly around the site model, "
              "pick buildings for their dimensions and the status of each fact, switch between massing, masterplan and "
              "status colours, and compare the model with the original footage frames.")
    html = html.replace("</title>", f"</title>\n<meta name=\"claude:search\" content=\"{_attr(search)}\">", 1)
    html = re.sub(r"<title>.*?</title>", f"<title>{_attr(name)} · 3D viewer</title>", html, count=1)
    if "STUDIO_STATIC" not in html or "/node_modules/" in html:
        raise RuntimeError("viewer index.html changed shape; update the webviewer stage")
    (out / "index.html").write_text(html)
    # same page with three.js from jsDelivr (pinned to the installed version), for hosts that serve only the
    # project's own files plus whitelisted CDNs; vendor/ is then not needed
    ver = json.loads((THREE / "package.json").read_text())["version"]
    cdn = html.replace('"./vendor/three/', f'"https://cdn.jsdelivr.net/npm/three@{ver}/').replace(
        '"glb": "export/site.glb"', '"glb": "export/site.gltf.json"')
    if "site.gltf.json" not in cdn:
        raise RuntimeError("could not point index.cdn.html at the glTF JSON copy")
    (out / "index.cdn.html").write_text(cdn)
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    n_files = sum(1 for f in out.rglob("*") if f.is_file())
    return {"outputs": ["export/web/index.html"], "files": n_files, "bytes": size, "three_files": n_vendor, "three_version": ver,
            "cameras": len(data.get("cameras") or []), "missing_images": missing,
            "note": "read-only snapshot of the current geometry; serve the folder with any static web server"}
