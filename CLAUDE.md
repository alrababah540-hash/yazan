# Repository guide for Claude

This repository holds two things:

1. **The existing real-estate film** (`scene/`, `render/`, `audio/`, `output/`, `docs/*.md` at the docs root; see `README.md`). **Do not modify it unless the user explicitly asks.**
2. **Real Estate 3D Studio** (`studio/`, `projects/`, `docs/studio/`): a reusable platform that turns reference material for any development into accurate 3D site models, web walkthroughs and cinematics.

## Studio quick reference

```
python3 -m studio new "Name" --developer D --city C --country X --outputs interactive,cinematic [--scale 1:500]
python3 -m studio ingest <slug> <masterplans|drawings|model_videos|model_photos|brochures|references> FILE...
python3 -m studio check <slug>            # schemas + provenance rules
python3 -m studio run <slug> <frames|gallery|reconstruct|detect|build|compare|export|preview|webviewer|review|cinematic|unreal|all>
python3 -m studio run <slug> review         # review stills + gallery export/review/index.html + export/review_package_<slug>.zip
python3 -m studio status <slug>
python3 -m studio geometry <slug> seed|seed-ground|snapshot|history | apply --file T.json | remove --ids X --note why
python3 -m studio geometry <slug> status --target boundary|<layer>:<id>.<field> --status S --note why
python3 -m studio calibrate <slug> --scale 1:500 --length-cm 240 [--units-length U] | --clear
python3 -m studio serve                   # dashboard + viewer: http://127.0.0.1:8765/  (viewer: /viewer/?project=<slug>)
node studio/tests/viewer_nav.cjs <viewer url> [shots dir]   # browser navigation check, desktop + phone
python3 -m unittest studio.tests.test_studio          # fast tests; STUDIO_E2E=1 for the full pipeline
bash tools/setup_all.sh                   # fresh machine: bpy, gltf tools, skills/plugins, studio deps
```

Further docs: `docs/studio/ARCHITECTURE.md` (design), `docs/studio/RECONSTRUCTION.md` (model units, calibration, editor), `docs/studio/VIEWER.md` (interactive viewer, live link, compare, static bundle), `docs/studio/REVIEW.md` (review package), `docs/studio/STATUS.md` (what works vs prototype), `docs/studio/ARCHITECTURE.md` §9 (architecture layer: reference facade skins in `architecture/*.json`, never in `site.glb`), `docs/studio/SKILL_ROUTING.md` (which skill to load for which stage).

## Rules (from the user; they apply to every project)

- **Positions and proportions:** preserve the actual masterplan geometry and building positions. `site.json` is the authority for placement.
- **Provenance:** every dimension is a fact with a status: `confirmed`, `measured`, `estimated`, `conceptual` (illustrative, e.g. brochure-render detail) or `placeholder`. Never present an estimate or conceptual detail as confirmed, and keep conceptual elements as separate objects from verified geometry. `confirmed` and `measured` need a `source` that exists in `sources/manifest.json`.
- **Nothing invented:** never invent floor plans, interior designs, facade rhythm, balconies or other details the sources don't show. Without a facade spec, a building is a plain mass. Interiors come only from supplied floor plans.
- **Isolation:** keep project assets isolated. Write only through `Project.path()`, inside `projects/<slug>/`.
- **Originals:** never overwrite, edit or move originals in `sources/`. Add new versions under new names. `studio verify` checks the hashes.
- **Uncalibrated reconstructions:** geometry from model footage is in model units (`"units": "model_units"`, 1000 u = table long side). Never present it as metres until `project.json` `calibration` is set; corrections go through `studio.core.geometry` (logged).
- **Gaps:** record open questions in `projects/<slug>/docs/open_questions.md` rather than guessing.
- **Testing:** work incrementally and test each stage. Don't claim a feature works unless it was run and checked.
- **Notation:** coordinates are site-local metres. In Blender +X is east and +Y north; in three.js +X is east and −Z north.
