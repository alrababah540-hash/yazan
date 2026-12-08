# Real Estate 3D Studio: architecture

A reusable platform that turns a development's reference material into an accurate 3D site model and then into web walkthroughs and cinematics. It works for any number of projects, developers, cities and project types. Each project is an isolated workspace.

```
sources (videos, photos, masterplans, drawings)        studio/ (shared code, never project data)
        │  ingest: copy, chmod 0444, sha256 manifest     ├─ core/     project, sources, facts, pipeline, schemas, capture
        ▼                                                ├─ stages/   one module per pipeline stage
projects/<slug>/                                         ├─ blender/  build_site.py + build_building.py (run in Blender)
  sources/  ──frames──► work/frames ──reconstruct──► work/sfm (cameras + sparse cloud, unscaled)
  site.json + buildings/*.json   (provenance facts, written from the sources by a person or agent)
        │ build (Blender, headless) + QA gate
        ▼
  models/site.blend, site.raw.glb ──export (gltf-transform + Khronos validator)──► export/site.glb
        │                                                     │
        ▼                                                     ▼
  renders/preview*.png ◄── preview (headless viewer)     studio/viewer (orbit · walk · fly-through · provenance)
  videos/flythrough.mp4 ◄── cinematic (renderAt(t) → ffmpeg)
  docs/provenance.md, export/validation.json
```

## 1. Workspaces

`python3 -m studio new "Name" --developer … --city … --outputs interactive,cinematic`, or the dashboard, copies `studio/template/project/` to `projects/<slug>/`. Set `STUDIO_PROJECTS_DIR` to keep workspaces (and their large media) on another disk. See the README that is generated in each workspace for its folder layout.

Isolation:
- Every write goes through `Project.path()`, which raises `PermissionError` for any path that resolves outside the workspace (`..`, absolute paths, symlinks).
- The film (`scene/`, `render/`, `audio/`, `output/`) sits outside the projects root, so the studio cannot write to it. The test suite checks with `git status` that the film is unchanged after every run.
- Each workspace has its own `.gitignore`. Git tracks the specs, configs, docs and source manifest; media and build outputs stay out of git.

## 2. Sources (never overwritten)

`Sources.ingest()` (CLI `studio ingest`, dashboard upload, `PUT /api/.../sources/<category>/<file>`):
- Refuses an existing destination name (`FileExistsError`). An original is never replaced.
- Reports identical content already stored under another name as `duplicate` and stores no second copy.
- Restricts file names to `A-Z a-z 0-9 space . _ - ( )`. A name must not start with `.`.
- Stores the copy read-only (0444) and records sha256, size, original name and time in `sources/manifest.json`.
- Runs under a lock, because uploads can arrive concurrently.

`studio verify` re-hashes every original. Note: `root` ignores the 0444 permission, so the read-only flag only stops accidental writes by normal users. The hash check is the real guarantee: it reports any changed or missing original. The test suite checks that it catches a modified file.

Source categories: `masterplans`, `drawings`, `model_videos`, `model_photos`, `brochures`, `references`.

## 3. Provenance facts (accuracy model)

Every number that shapes the model is a **fact**: `{value, status, source, note, tolerance_m}`.

| status | meaning | needs `source` |
|---|---|---|
| `confirmed` | read directly off an authoritative drawing/masterplan dimension | yes |
| `measured` | measured by us (scaled drawing, model photo/video, reconstruction); give `tolerance_m` | yes |
| `estimated` | inferred (floor count × typical storey height, partly visible facade rhythm) | no |
| `conceptual` | illustrative/marketing design (brochure renders, AI imagery), not confirmed as the actual project | no |
| `placeholder` | no reference at all; exists only so the pipeline can run | no |

`source` is a path under `sources/` exactly as listed in the manifest, optionally with an anchor (`masterplans/plan.pdf#p3`). The check (`studio check`, which also runs before every build) rejects:
- unknown source ids;
- `confirmed`/`measured` facts without a source;
- unknown statuses;
- JSON-Schema violations (`studio/schema/*.schema.json`);
- any `interior` / `floor_plans` key in building or site specs.

The builder stamps each generated object with `provenance_status`: the **weakest** status among all the facts it used, placement included. It also stamps `provenance_facts` (the list of facts behind the object), `component` and `building_id`. These travel as glTF node extras, and the viewer reads them as `userData`:
- Provenance mode colours confirmed green, measured blue, estimated amber, conceptual purple, placeholder red, and symbolic elements (trees) grey.
- Clicking an element lists its facts and their sources.

The export stage fails if any node loses its extras during optimisation.

What the builder will not do:
- **Facades:** with no facade spec, a volume is built as a plain mass. It does not invent windows, balconies or rhythm.
- **Trees:** trees are marked `symbolic`. Their position and height come from the data, but the shape is generic.
- **Interiors:** interiors and floor plans are never generated. Interiors are an output type only for projects that supply floor plans, and that stage is not built yet.

## 4. Pipeline stages

Each stage is a module in `studio/stages/` that exposes `TITLE`, `REQUIRES`, `available(project) → (ok, reason)` and `run(project, progress) → result`. To add a stage, write the module and add its name to `STAGE_ORDER` in `core/pipeline.py`.
- `logs/status.json` holds the state, progress, message, heartbeat and result of each stage. A stage marked running with no heartbeat for 10 minutes shows as `stale`.
- `logs/events.jsonl` is the append-only history.
- A per-stage lock stops the same stage from running twice in parallel.
- An unavailable stage reports why: a missing tool, missing inputs, or a previous stage that hasn't run.

| stage | does | tools |
|---|---|---|
| `frames` | sharp key frames from model videos (2 fps; drops frames whose Laplacian variance is under 35 % of the median) | ffmpeg, OpenCV |
| `reconstruct` | SfM: camera poses and a sparse point cloud of the physical model (prototype) | pycolmap 4.2 (CPU) |
| `build` | site + buildings in Blender from `site.json`/`buildings/*.json`; blender-asset-qa gate; `docs/provenance.md` | bpy 5.3 wheel, blender-core runner, blender-asset-qa |
| `export` | dedup → weld → prune → meshopt; Khronos glTF-Validator; provenance-survival check | gltf-transform 4.5, gltf-validator |
| `preview` | stills (materials + provenance) and a scripted walk check through the real viewer | Playwright + SwiftShader |
| `webviewer` | static viewer bundle in `export/web/` (vendored three.js, model, facts, footage frames) | Python only |
| `cinematic` | fly-through MP4: the viewer's deterministic `renderAt(t)`, frame by frame, into H.264 | Playwright, ffmpeg |
| `unreal` | reports availability only (needs an Unreal workstation) | — |

Blender's own Draco/meshopt/KTX2 export options are silently ignored by the `bpy` wheel (`docs/blender/capability_audit.md`), so all compression happens in `export` with gltf-transform.

## 5. Coordinates and units

Site-local metres. In Blender, +X is east and +Y north. In glTF/three.js, +X is east, +Y up and −Z north. `site.json` places each building by position, rotation and ground level; a building spec describes the building in its own local frame. `project.json.geo` (anchor, true north, CRS) is reserved for tying the site to the masterplan or world coordinates; nothing uses it yet. `model_scale` (e.g. `1:500`) is needed to turn measurements of the physical model into real metres.

## 6. Viewer (`studio/viewer/`)

The viewer is plain ES modules plus three.js 0.170, using the same `node_modules/three` copy the film uses, read-only.
- **Orbit:** OrbitControls, framed to the site bounds.
- **Walk:** PointerLockControls, WASD/arrow keys, Shift to run. Eye height and walking speed come from `scenes/walkthrough.json`. A downward ray keeps the walker on the ground; steps up to 0.45 m are allowed. Rays at 0.5 m and 1.3 m with a 0.35 m body radius stop the walker at walls.
- **Fly-through:** the same deterministic path the cinematic stage renders.
- **Provenance:** shading toggle and click-to-inspect panel.
- **Rendering:** logarithmic depth buffer, because site layers sit millimetres apart and a near plane of 5 cm would otherwise z-fight at site scale.
- **Hooks** on `window.__studio`, used by the preview and cinematic stages and the tests (full list and the Phase 4 viewer design in `VIEWER.md`): `ready`, `renderAt`, `renderStill`, `setMode`, `setShade`, `stats`, `teleport`, `walkTest`, `state`, `setView`, `setDisplay`, `openCompare`, `applyDraft`, `fpStep`.

## 7. Server and dashboard (`studio/server.py`, `studio/web/`)

`python3 -m studio serve` starts a Python stdlib `ThreadingHTTPServer` on 127.0.0.1:8765. It has no authentication, so keep it on localhost (or behind an authenticating proxy) when deployed.
- **Static files:** it serves the dashboard, the viewer, `node_modules/three`, and only the `export`, `renders`, `videos`, `docs` and `scenes` folders of a project. It never serves `sources/`, `project.json`, `work/` or `logs/`. Paths are resolved and checked against their root, and slugs are pattern-checked.
- **API:** listed in the module docstring.
- **Uploads:** streamed to `work/uploads`, then handed to `ingest`; up to 20 GB per file.
- **Video:** Range requests are supported, so video can seek.
- **Stages:** each run starts in a background thread, and the dashboard polls the project's status every 2 s while one is running.

## 8. Scaling to more projects, developers and cities

- **Isolated projects:** a project is a folder, so many projects simply coexist. `STUDIO_PROJECTS_DIR` moves them to bulk storage, and the code holds no project-specific state.
- **Developers, cities and types:** developer, city, country, type and outputs are config fields. Nothing in the code is specific to Abu Dhabi or to Aldar.
- **New building types:** a new building type means extending `building.schema.json` and `build_building.py`. For example, villas would need pitched roofs, and towers stepped massing. The provenance stamping rule stays the same.
- **Heavier work:** a heavy stage can move to another machine (Unreal, GPU Cycles, a GPU SfM). It has the same interface, and its `available()` checks for the tool.

## 9. Architecture layer (reference detail, Phase 5)

Facade detail is a separate layer that dresses the verified massing and never changes it.

- **Files:** `projects/<slug>/architecture/<building>.json`, schema `studio/schema/architecture.schema.json`, rules in `studio/core/architecture.py`.
- **Skins:** each file holds skins: `grid` (window grid), `tiles` (coloured tile screens, optionally only on faces toward a point and within a height range) or `bands` (floor slabs/balcony edges over a glazing shell). Each skin names the masses it follows; the viewer computes the cross-section at any height with the same twist/taper rules as the massing.
- **Classes:** `reference` (supported by project references) or `estimated` (estimated from references). There is no AI class: AI enhancement stays in labelled presentation outputs.
- **Statuses:** every fact in a skin is `estimated` (for example as-built photos, counts read off references) or `conceptual` (renders and sales-model detail). Each one cites a manifest source. `studio check` refuses `confirmed`/`measured`, missing or unknown sources, and unknown masses.
- **Output:** viewer option *Reference detail*; review section I with a table in the accuracy report; `export/site_detail.glb` (separate). `export/site.glb` never contains skins.
- **External references:** they go to `sources/references/` with a note giving the URL, the credit and "reference only, internal use". `sources/` is git-ignored and is never put in the review ZIP.
