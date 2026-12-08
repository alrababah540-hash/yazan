"""Real Estate 3D Studio command line.

  python3 -m studio new "Name" [--developer D] [--city C] [--country X] [--type residential] [--outputs interactive,cinematic] [--scale 1:500]
  python3 -m studio list
  python3 -m studio show <project>
  python3 -m studio ingest <project> <category> <file>... [--note TEXT]
  python3 -m studio verify <project>                 # re-hash originals
  python3 -m studio check <project>                  # validate site.json + buildings (provenance)
  python3 -m studio run <project> <stage|all>        # stages: frames gallery reconstruct build export preview cinematic unreal
  python3 -m studio status <project>
  python3 -m studio serve [--port 8765]              # dashboard + viewer at http://127.0.0.1:8765/
"""
import argparse
import json
import sys

from .core.pipeline import STAGE_ORDER, Pipeline
from .core.project import OUTPUT_TYPES, SOURCE_CATEGORIES, Project
from .core.sources import Sources


def _print(x):
    print(json.dumps(x, indent=2, ensure_ascii=False))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio", description="Real Estate 3D Studio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("name")
    n.add_argument("--slug")
    n.add_argument("--developer", default="")
    n.add_argument("--city", default="")
    n.add_argument("--country", default="")
    n.add_argument("--type", default="residential")
    n.add_argument("--outputs", default="interactive", help=",".join(OUTPUT_TYPES))
    n.add_argument("--scale", default=None, help="physical model scale, e.g. 1:500")
    n.add_argument("--sample", action="store_true", help="fill with the synthetic sample site (placeholders) to test the pipeline")
    sub.add_parser("list")
    for c in ("show", "verify", "check", "status"):
        sub.add_parser(c).add_argument("project")
    i = sub.add_parser("ingest")
    i.add_argument("project")
    i.add_argument("category", choices=list(SOURCE_CATEGORIES))
    i.add_argument("files", nargs="+")
    i.add_argument("--note", default="")
    r = sub.add_parser("run")
    r.add_argument("project")
    r.add_argument("stage", choices=STAGE_ORDER + ["all"])
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args(argv)

    if a.cmd == "new":
        p = Project.create(a.name, a.developer, a.city, a.country, a.type, [o for o in a.outputs.split(",") if o], a.scale, slug=a.slug, sample=a.sample)
        _print({"created": p.slug, "path": str(p.root)})
    elif a.cmd == "list":
        _print([{k: Project(s).config.get(k) for k in ("slug", "name", "developer", "city", "status")} for s in Project.list()])
    elif a.cmd == "show":
        _print(Project(a.project).summary())
    elif a.cmd == "ingest":
        src = Sources(Project(a.project))
        res = []
        for f in a.files:
            try:
                res.append(src.ingest(f, a.category, note=a.note))
            except (FileExistsError, ValueError, FileNotFoundError) as e:
                res.append({"file": f, "status": "refused", "reason": str(e)})
        _print(res)
        return 1 if any(r["status"] == "refused" for r in res) else 0
    elif a.cmd == "verify":
        v = Sources(Project(a.project)).verify()
        _print(v)
        return 1 if v["problems"] else 0
    elif a.cmd == "check":
        from .stages.build import check_specs
        res = check_specs(Project(a.project))
        _print(res)
        return 1 if res["problems"] else 0
    elif a.cmd == "status":
        st = Pipeline(Project(a.project)).status()
        for s in st:
            flag = s["state"] if s["available"] else f"unavailable ({s['reason']})"
            print(f"{s['stage']:<12} {flag:<60.60} {s['message'][:60]}")
    elif a.cmd == "run":
        pl = Pipeline(Project(a.project))
        if a.stage == "all":
            rep = pl.run_all()
            _print(rep)
            return 1 if any(r["state"] == "failed" for r in rep) else 0
        _print(pl.run(a.stage))
    elif a.cmd == "serve":
        from .server import serve
        serve(a.host, a.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
