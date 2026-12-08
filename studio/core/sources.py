"""Reference-material intake. Originals are never modified or overwritten.

ingest():  copies a file into sources/<category>/, records sha256/size/time in sources/manifest.json,
           then makes the copy read-only. A file whose name already exists is refused (even with the
           same content); identical content under another name is reported as a duplicate and skipped.
"""
import hashlib
import json
import mimetypes
import os
import shutil
import stat
import threading
from pathlib import Path

from .project import SOURCE_CATEGORIES, now

SAFE_NAME = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._- ()")

_ingest_lock = threading.Lock()


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def kind_of(name):
    m = (mimetypes.guess_type(name)[0] or "").split("/")[0]
    ext = Path(name).suffix.lower()
    if ext in (".pdf",):
        return "pdf"
    if ext in (".dwg", ".dxf", ".ifc", ".skp", ".3dm", ".rvt"):
        return "cad"
    return m or "other"


class Sources:
    def __init__(self, project):
        self.p = project
        self.manifest_path = project.path("sources", "manifest.json")

    def manifest(self):
        if self.manifest_path.is_file():
            return json.loads(self.manifest_path.read_text())
        return {"files": []}

    def _save(self, m):
        tmp = self.p.path("sources", "manifest.json.tmp")
        tmp.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
        tmp.replace(self.manifest_path)

    def counts(self):
        out = {c: 0 for c in SOURCE_CATEGORIES}
        for f in self.manifest()["files"]:
            out[f["category"]] = out.get(f["category"], 0) + 1
        return out

    def files(self, category=None, kind=None):
        return [f for f in self.manifest()["files"] if (category is None or f["category"] == category) and (kind is None or f["kind"] == kind)]

    def ingest(self, src, category, name=None, note="", move=False, original_name=None):
        with _ingest_lock:   # manifest.json is read-modify-written; uploads can arrive concurrently
            return self._ingest(src, category, name, note, move, original_name)

    def _ingest(self, src, category, name, note, move, original_name):
        if category not in SOURCE_CATEGORIES:
            raise ValueError(f"category must be one of {list(SOURCE_CATEGORIES)}")
        src = Path(src)
        if not src.is_file():
            raise FileNotFoundError(src)
        name = name or src.name
        if not name or set(name) - SAFE_NAME or name.startswith("."):
            raise ValueError(f"unsafe file name {name!r} (letters, digits, space . _ - ( ) only)")
        dst = self.p.path("sources", category, name)
        if dst.exists():
            raise FileExistsError(f"sources/{category}/{name} already exists; originals are never overwritten (rename the new file)")
        digest = sha256(src)
        m = self.manifest()
        dup = next((f for f in m["files"] if f["sha256"] == digest), None)
        if dup:
            return {"status": "duplicate", "existing": dup["path"]}
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.move if move else shutil.copy2)(src, dst)
        os.chmod(dst, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)      # read-only original
        rec = {"path": f"sources/{category}/{name}", "category": category, "kind": kind_of(name), "bytes": dst.stat().st_size,
               "sha256": digest, "ingested": now(), "original_name": original_name or src.name, "note": note}
        m["files"].append(rec)
        self._save(m)
        from .pipeline import Pipeline
        Pipeline(self.p).log("ingest", "added", {"path": rec["path"], "bytes": rec["bytes"]})
        cfg = self.p.config
        if cfg.get("status") == "awaiting_sources":
            cfg["status"] = "sources_received"
            self.p.save_config(cfg)
        return {"status": "added", **rec}

    def verify(self):
        """Re-hash every original; report anything missing or changed."""
        bad = []
        for f in self.manifest()["files"]:
            p = self.p.path(f["path"])
            if not p.is_file():
                bad.append({"path": f["path"], "problem": "missing"})
            elif sha256(p) != f["sha256"]:
                bad.append({"path": f["path"], "problem": "content changed"})
        return {"checked": len(self.manifest()["files"]), "problems": bad}
