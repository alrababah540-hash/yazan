"""Real Estate 3D Studio command line.

  python3 -m studio new "Name" [--developer D] [--city C] [--country X] [--type residential] [--outputs interactive,cinematic] [--scale 1:500]
  python3 -m studio list
  python3 -m studio show <project>
  python3 -m studio ingest <project> <category> <file>... [--note TEXT]
  python3 -m studio verify <project>                 # re-hash originals
  python3 -m studio check <project>                  # validate site.json + buildings (provenance)
  python3 -m studio run <project> <stage|all>        # stages: frames gallery reconstruct detect build compare export preview cinematic unreal
  python3 -m studio status <project>
  python3 -m studio calibrate <project> --scale 1:500 --length-cm 240 [--units-length 1000] [--note T] | --clear
  python3 -m studio geometry <project> seed|seed-ground|snapshot|history [--ids D01,D02]
  python3 -m studio geometry <project> apply --file trace.json | remove --ids B03 --note why
  python3 -m studio geometry <project> checkpoint --name N --note why | checkpoints
  python3 -m studio geometry <project> status --target boundary|<layer>:<id>.<field> --status S --note why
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
    c = sub.add_parser("calibrate")
    c.add_argument("project")
    c.add_argument("--scale")
    c.add_argument("--length-cm", type=float)
    c.add_argument("--units-length", type=float, help="the same length in model units (default: table long side, 1000 u)")
    c.add_argument("--note", default="")
    c.add_argument("--clear", action="store_true")
    g = sub.add_parser("geometry")
    g.add_argument("project")
    g.add_argument("action", choices=["seed", "seed-ground", "snapshot", "history", "apply", "remove", "checkpoint", "checkpoints", "status"])
    g.add_argument("--ids", default="")
    g.add_argument("--target", default="")
    g.add_argument("--status", default="")
    g.add_argument("--file")
    g.add_argument("--note", default="")
    g.add_argument("--name", default="")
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
    elif a.cmd == "calibrate":
        from .core import calibration
        p = Project(a.project)
        if a.clear:
            calibration.set_calibration(p, clear=True)
        else:
            if not (a.scale and a.length_cm):
                raise SystemExit("--scale and --length-cm are required (or --clear)")
            calibration.set_calibration(p, a.scale, a.length_cm, "custom" if a.units_length else "table_long_side", a.units_length, a.note)
        _print({"units": calibration.describe(p), "calibration": calibration.get(p)})
    elif a.cmd == "geometry":
        from .core import geometry
        p = Project(a.project)
        if a.action == "seed":
            _print({"created": geometry.seed_from_candidates(p, [i for i in a.ids.split(",") if i] or None)})
        elif a.action == "seed-ground":
            _print(geometry.seed_ground(p))
        elif a.action == "snapshot":
            _print(geometry.snapshot(p))
        elif a.action == "apply":
            import json as _j
            _print(geometry.apply_trace(p, _j.loads(open(a.file).read()), who="reconstruction"))
        elif a.action == "remove":
            _print([geometry.remove_building(p, i, a.note, who="cli") for i in a.ids.split(",") if i])
        elif a.action == "checkpoint":
            _print(geometry.checkpoint(p, a.name, a.note))
        elif a.action == "checkpoints":
            _print(geometry.checkpoints(p))
        elif a.action == "status":
            _print(geometry.set_site_status(p, a.target, a.status, a.note, who="cli"))
        else:
            for r in geometry.history(p):
                print(f"{r['t']}  {r['who']:<10} {r['action']:<6} {r['building']:<8} {r['note']}")
    elif a.cmd == "serve":
        from .server import serve
        serve(a.host, a.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
