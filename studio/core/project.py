"""Project workspaces: creation from the template, lookup, config, path isolation.

Every write the platform makes goes through Project.path(), which refuses any path that
resolves outside the project's own folder. The film at the repository root (scene/, render/,
audio/, output/) is therefore never touched: it is not under the projects root.
"""
import datetime as _dt
import json
import os
import re
import shutil
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
REPO = STUDIO.parent
TEMPLATE = STUDIO / "template" / "project"
SCHEMA_VERSION = 1

# Folder layout of every workspace (created from the template; documented in docs/studio/ARCHITECTURE.md)
SOURCE_CATEGORIES = {
    "masterplans": "Masterplans, site plans, plot/affection plans (PDF, DWG export, images)",
    "drawings": "Architectural drawings: elevations, sections, floor plans",
    "model_videos": "Videos of the physical scale model",
    "model_photos": "Photographs of the physical scale model",
    "brochures": "Marketing brochures, renders supplied by the developer",
    "references": "Other reference material (site photos, material samples, specs)",
}
# Created explicitly: empty folders are not tracked by git, and the template's .gitignore hides some of them.
WORKSPACE_DIRS = ["buildings", "gallery", "work", "models", "export", "renders", "videos", "scenes", "interiors", "docs", "logs"]
OUTPUT_TYPES = {
    "interactive": "Three.js interactive site viewer (orbit + first-person walk)",
    "cinematic": "Cinematic fly-through video",
    "stills": "Still renders",
    "unreal": "Unreal Engine scene (needs an Unreal workstation)",
    "interiors": "Apartment interiors (only from supplied floor plans)",
}


def projects_root():
    """STUDIO_PROJECTS_DIR lets large media live on another disk/volume; default ./projects."""
    return Path(os.environ.get("STUDIO_PROJECTS_DIR", REPO / "projects")).resolve()


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not s:
        raise ValueError("project name gives an empty slug")
    return s[:60]


def now():
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


class Project:
    def __init__(self, slug):
        self.slug = slug
        self.root = (projects_root() / slug).resolve()
        if not (self.root / "project.json").is_file():
            raise FileNotFoundError(f"no project '{slug}' under {projects_root()}")

    # ---- isolation guard
    def path(self, *parts):
        p = (self.root.joinpath(*parts)).resolve()
        if p != self.root and self.root not in p.parents:
            raise PermissionError(f"path escapes project '{self.slug}': {p}")
        return p

    # ---- config
    @property
    def config(self):
        return json.loads((self.root / "project.json").read_text())

    def save_config(self, cfg):
        cfg["updated"] = now()
        tmp = self.path("project.json.tmp")
        tmp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
        tmp.replace(self.path("project.json"))

    def update(self, **fields):
        cfg = self.config
        allowed = {"name", "developer", "city", "country", "project_type", "outputs", "model_scale", "geo", "notes", "status", "pipeline"}   # calibration: core/calibration.py
        for k, v in fields.items():
            if k not in allowed:
                raise KeyError(f"field '{k}' is not editable")
            if k == "outputs":
                bad = set(v) - set(OUTPUT_TYPES)
                if bad:
                    raise ValueError(f"unknown output types {sorted(bad)}")
            cfg[k] = v
        self.save_config(cfg)
        return cfg

    def summary(self):
        from .pipeline import Pipeline
        from .sources import Sources
        cfg = self.config
        return {**cfg, "sources": Sources(self).counts(), "stages": Pipeline(self).status()}

    @staticmethod
    def list():
        root = projects_root()
        if not root.is_dir():
            return []
        return sorted(p.name for p in root.iterdir() if (p / "project.json").is_file())

    @staticmethod
    def create(name, developer="", city="", country="", project_type="residential", outputs=None, model_scale=None, slug=None, sample=False):
        slug = slug or slugify(name)
        dst = projects_root() / slug
        if dst.exists():
            raise FileExistsError(f"project '{slug}' already exists: {dst}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(TEMPLATE, dst)
        for keep in dst.rglob(".keep"):
            keep.unlink()          # template keeps empty dirs in git with .keep; workspaces don't need them
        for d in WORKSPACE_DIRS:
            (dst / d).mkdir(exist_ok=True)
        for cat in SOURCE_CATEGORIES:
            (dst / "sources" / cat).mkdir(parents=True, exist_ok=True)
        cfg = {
            "schema_version": SCHEMA_VERSION, "slug": slug, "name": name, "developer": developer, "city": city,
            "country": country, "project_type": project_type, "outputs": outputs or ["interactive"],
            "model_scale": model_scale,          # physical model scale, e.g. "1:500" (needed to convert model measurements)
            "geo": {"anchor": None, "true_north_deg": None, "crs": None,
                    "note": "site-local metres: +X east, +Y north in Blender (+X east, -Z north in three.js)"},
            "status": "awaiting_sources", "created": now(), "updated": now(), "notes": "",
        }
        (dst / "project.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
        readme = (dst / "README.md").read_text()
        for k, v in {"NAME": name, "SLUG": slug, "DEVELOPER": developer or "—", "CITY": city or "—", "COUNTRY": country or "—",
                     "TYPE": project_type, "CREATED": cfg["created"][:10]}.items():
            readme = readme.replace("{{" + k + "}}", v)
        (dst / "README.md").write_text(readme)
        if sample:   # synthetic fixture site (all placeholder facts) to exercise the pipeline end to end
            shutil.copy2(STUDIO / "template" / "sample" / "site.json", dst / "site.json")
            for f in (STUDIO / "template" / "sample" / "buildings").glob("*.json"):
                shutil.copy2(f, dst / "buildings" / f.name)
            cfg["status"] = "sample_fixture"
            cfg["notes"] = "Synthetic sample: every value is a placeholder. Not a real development."
            (dst / "project.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
        p = Project(slug)
        from .pipeline import Pipeline
        Pipeline(p).log("project", "created", {"name": name})
        return p
