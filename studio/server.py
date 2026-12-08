"""Real Estate 3D Studio local server: dashboard, viewer and JSON API (Python stdlib only).

  python3 -m studio serve [--port 8765]      ->  http://127.0.0.1:8765/

Static:
  /                       studio/web/index.html (dashboard)
  /web/*, /viewer/*       studio/web, studio/viewer
  /node_modules/three/*   three.js (same copy the film uses; read only)
  /projects/<slug>/<sub>/*  only export, renders, videos, docs, scenes of a project (never sources/)
API:
  GET   /api/meta                                   stages, source categories, output types
  GET   /api/projects                               list
  POST  /api/projects                {name, developer, city, country, project_type, outputs, model_scale}
  GET   /api/projects/<slug>                        config + source counts + stage status
  PATCH /api/projects/<slug>         {outputs | notes | name | ...}
  GET   /api/projects/<slug>/sources                manifest
  PUT   /api/projects/<slug>/sources/<category>/<filename>   raw body upload -> Sources.ingest (read-only original)
  POST  /api/projects/<slug>/run/<stage|all>        starts the stage in a background thread
  GET   /api/projects/<slug>/events?n=50            tail of logs/events.jsonl
  GET   /api/projects/<slug>/calibration            units, calibration, history
  POST  /api/projects/<slug>/calibration {model_scale, physical_length_cm, reference, model_units_length, source_note} | {clear: true}
  GET   /api/projects/<slug>/geometry               editor data: original reconstruction + corrected site/buildings + cameras
  PUT   /api/projects/<slug>/geometry/<building_id> {site_entry, spec, note}   save a corrected building (logged)
  POST  /api/projects/<slug>/geometry/<building_id>/reset   back to the original reconstruction (logged)
  GET   /api/projects/<slug>/geometry/version        token that changes with any geometry change (live viewer)
  GET   /api/projects/<slug>/viewer-data             buildings (facts + world masses), groups, units, cameras, ortho
  DELETE /api/projects/<slug>/geometry/<building_id>?note=  remove a building (spec kept in buildings/removed/, logged)
Binds to 127.0.0.1 by default: there is no authentication.
"""
import json
import mimetypes
import re
import shutil
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from .core.pipeline import STAGE_ORDER, Pipeline, stage_module
from .core.project import OUTPUT_TYPES, REPO, SOURCE_CATEGORIES, STUDIO, Project
from .core.sources import Sources

MAX_UPLOAD = 20 * 1024 ** 3                     # 20 GB per file (model videos can be large)
PUBLIC_SUBDIRS = {"export", "renders", "videos", "docs", "scenes", "gallery"}
STATIC_ROOTS = {"web": STUDIO / "web", "viewer": STUDIO / "viewer",
                "node_modules/three": REPO / "node_modules" / "three"}
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("model/gltf-binary", ".glb")
mimetypes.add_type("text/markdown", ".md")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,59}$")


def safe_join(root, rel):
    """Resolve rel under root; None if it escapes (.., symlinks) or does not exist as a file."""
    root = Path(root).resolve()
    if rel == "" or rel.endswith("/"):
        rel += "index.html"                 # directory URL -> its index.html
    p = (root / rel).resolve()
    if root not in p.parents or not p.is_file():
        return None
    return p


class Handler(BaseHTTPRequestHandler):
    server_version = "RealEstate3DStudio/0.1"

    def log_message(self, fmt, *a):          # quiet; events are logged per project
        pass

    # ---- helpers
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _err(self, code, msg):
        self._json({"error": msg}, code)

    def _body_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 1 << 20:
            raise ValueError("JSON body too large")
        return json.loads(self.rfile.read(n) or b"{}")

    def _file(self, path):
        size = path.stat().st_size
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)$", rng or "")
        if m and (m.group(1) or m.group(2)):        # video seeking in the browser needs Range
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def _project(self, slug):
        if not SLUG_RE.match(slug):
            raise FileNotFoundError(slug)
        return Project(slug)

    # ---- routing
    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")

    def do_PUT(self):
        self._route("PUT")

    def do_PATCH(self):
        self._route("PATCH")

    def do_DELETE(self):
        self._route("DELETE")

    def _route(self, method):
        u = urlparse(self.path)
        path = unquote(u.path)
        try:
            if path.startswith("/api/"):
                return self._api(method, [s for s in path[5:].split("/") if s], parse_qs(u.query))
            if method != "GET":
                return self._err(405, "method not allowed")
            if path in ("/", "/index.html"):
                return self._file(STUDIO / "web" / "index.html")
            for prefix, root in STATIC_ROOTS.items():
                if path.startswith(f"/{prefix}/"):
                    f = safe_join(root, path[len(prefix) + 2:])
                    return self._file(f) if f else self._err(404, "not found")
            parts = path.strip("/").split("/")
            if len(parts) >= 3 and parts[0] == "projects" and parts[2] in PUBLIC_SUBDIRS:
                p = self._project(parts[1])
                f = safe_join(p.path(parts[2]), "/".join(parts[3:]))
                return self._file(f) if f else self._err(404, "not found")
            return self._err(404, "not found")
        except FileNotFoundError as e:
            self._err(404, f"not found: {e}")
        except (PermissionError, ValueError, KeyError, FileExistsError, json.JSONDecodeError) as e:
            self._err(400, f"{type(e).__name__}: {e}")
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # noqa: BLE001
            self._err(500, f"{type(e).__name__}: {e}")

    def _api(self, method, seg, q):
        if seg == ["meta"]:
            return self._json({"stages": [{"stage": s, "title": stage_module(s).TITLE} for s in STAGE_ORDER],
                               "source_categories": SOURCE_CATEGORIES, "output_types": OUTPUT_TYPES})
        if seg == ["projects"]:
            if method == "GET":
                out = []
                for s in Project.list():
                    c = Project(s).config
                    out.append({k: c.get(k) for k in ("slug", "name", "developer", "city", "country", "status", "outputs", "updated")})
                return self._json(out)
            if method == "POST":
                b = self._body_json()
                if not str(b.get("name", "")).strip():
                    raise ValueError("name is required")
                outputs = b.get("outputs") or ["interactive"]
                bad = set(outputs) - set(OUTPUT_TYPES)
                if bad:
                    raise ValueError(f"unknown output types {sorted(bad)}")
                p = Project.create(b["name"].strip(), b.get("developer", ""), b.get("city", ""), b.get("country", ""),
                                   b.get("project_type") or "residential", outputs, b.get("model_scale") or None)
                return self._json(p.summary(), 201)
        if len(seg) >= 2 and seg[0] == "projects":
            p = self._project(seg[1])
            rest = seg[2:]
            if not rest and method == "GET":
                return self._json(self._with_results(p))
            if not rest and method == "PATCH":
                b = self._body_json()
                b.pop("status", None)          # status is set by the pipeline, not the UI
                p.update(**b)
                return self._json(self._with_results(p))
            if rest == ["sources"] and method == "GET":
                return self._json(Sources(p).manifest())
            if len(rest) == 3 and rest[0] == "sources" and method == "PUT":
                return self._upload(p, rest[1], rest[2])
            if len(rest) == 2 and rest[0] == "run" and method == "POST":
                pl = Pipeline(p)
                stages = STAGE_ORDER if rest[1] == "all" else [rest[1]]
                for s in stages:
                    stage_module(s)          # KeyError -> 400 for unknown stage
                if rest[1] == "all":
                    threading.Thread(target=pl.run_all, daemon=True).start()
                else:
                    ok, why = stage_module(rest[1]).available(p)
                    if not ok:
                        return self._err(409, f"stage '{rest[1]}' unavailable: {why}")
                    pl.run_async(rest[1])
                return self._json({"started": stages}, 202)
            if rest == ["calibration"]:
                from .core import calibration
                if method == "POST":
                    b = self._body_json()
                    if b.get("clear"):
                        calibration.set_calibration(p, clear=True)
                    else:
                        calibration.set_calibration(p, b.get("model_scale"), b.get("physical_length_cm"), b.get("reference") or "table_long_side",
                                                    b.get("model_units_length"), b.get("source_note", ""))
                    Pipeline(p).log("calibration", "changed", {"calibration": calibration.get(p)["status"]})
                return self._json({"units": calibration.units(p), "describe": calibration.describe(p), "calibration": calibration.get(p),
                                   "table_long_side_u": calibration.SITE_FRAME_LONG_SIDE})
            if rest and rest[0] == "geometry":
                from .core import geometry
                if rest == ["geometry"] and method == "GET":
                    return self._json(geometry.editor_data(p))
                if rest == ["geometry", "version"] and method == "GET":
                    return self._json({"version": geometry.version(p)})
                if len(rest) == 2 and method == "PUT":
                    b = self._body_json()
                    return self._json(geometry.save_building(p, rest[1], b.get("site_entry"), b.get("spec"), b.get("note", ""), who="dashboard"))
                if len(rest) == 3 and rest[2] == "reset" and method == "POST":
                    return self._json(geometry.reset_building(p, rest[1], who="dashboard"))
                if len(rest) == 2 and method == "DELETE":
                    return self._json(geometry.remove_building(p, rest[1], (q.get("note") or [""])[0], who="dashboard"))
            if rest == ["viewer-data"] and method == "GET":
                from .core import geometry
                return self._json(geometry.viewer_data(p))
            if rest == ["events"] and method == "GET":
                n = min(int((q.get("n") or ["50"])[0]), 1000)
                ev = p.path("logs", "events.jsonl")
                lines = ev.read_text().splitlines()[-n:] if ev.is_file() else []
                return self._json([json.loads(x) for x in lines])
        return self._err(404, "unknown API route")

    RESULT_FILES = {"glb": "export/site.glb", "validation": "export/validation.json", "provenance_report": "docs/provenance.md",
                    "preview": "renders/preview.png", "preview_provenance": "renders/preview_provenance.png",
                    "flythrough": "videos/flythrough.mp4", "gallery": "gallery/index.html",
                    "buildings_report": "docs/buildings_report.md"}

    def _with_results(self, p):
        """Project summary plus which result files exist (and their mtime, for cache busting)."""
        out = p.summary()
        res = {}
        for k, rel in self.RESULT_FILES.items():
            f = p.path(rel)
            if f.is_file():
                res[k] = {"url": f"/projects/{p.slug}/{rel}", "mtime": int(f.stat().st_mtime)}
        out["results"] = res
        return out

    def _upload(self, p, category, filename):
        if category not in SOURCE_CATEGORIES:
            raise ValueError(f"unknown category '{category}'")
        n = int(self.headers.get("Content-Length") or -1)
        if n < 0:
            return self._err(411, "Content-Length required")
        if n > MAX_UPLOAD:
            return self._err(413, "file too large")
        tmpdir = p.path("work", "uploads")
        tmpdir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=tmpdir, delete=False) as t:
            left = n
            while left > 0:
                chunk = self.rfile.read(min(1 << 20, left))
                if not chunk:
                    break
                t.write(chunk)
                left -= len(chunk)
            tmp = Path(t.name)
        try:
            if left:
                raise ValueError("upload truncated")
            note = (self.headers.get("X-Note") or "")[:500]
            res = Sources(p).ingest(tmp, category, name=filename, note=note, move=True, original_name=filename)
        except FileExistsError as e:
            return self._json({"status": "refused", "reason": str(e)}, 409)
        finally:
            tmp.unlink(missing_ok=True)
        return self._json(res, 201 if res.get("status") != "duplicate" else 200)


def make_server(host="127.0.0.1", port=8765):
    return ThreadingHTTPServer((host, port), Handler)


def serve(host="127.0.0.1", port=8765):
    srv = make_server(host, port)
    print(f"Real Estate 3D Studio on http://{host}:{srv.server_address[1]}/  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def background_server():
    """Ephemeral server on a free port for headless capture stages. Returns (server, base_url)."""
    srv = make_server("127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"
