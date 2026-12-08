# Real Estate 3D Studio: what works vs what is still a prototype

Status as of 2026-12-08, version 0.1.0. "Tested" means it was run here, in a Linux container with no GPU, and the result was checked. Re-run everything with `STUDIO_E2E=1 python3 -m unittest studio.tests.test_studio` (21 fast tests + 2 end-to-end; Phase 3 added the model-units, geometry and trace tests; Phase 4 the viewer API, bundle and browser navigation tests).

## Working (tested)

| part | evidence |
|---|---|
| Project creation (CLI, API, dashboard) | template copied; README filled in; `project.json` valid against `project.schema.json` |
| Isolation guard | `..`/absolute paths raise `PermissionError`; film files unchanged after the test run (checked with `git status`) |
| Source ingest | 0444 copies plus sha256 manifest. A same-name upload is refused (409); identical content is reported as `duplicate`. Unsafe names and unknown categories are rejected. |
| `verify` | detects a modified original (tested by tampering as root) |
| Facts + schemas | confirmed/measured without a source, unknown source id, bad status and `interior` keys are all rejected |
| `frames` stage | 16/16 sharp frames from an 8 s test video (2 fps). Blur and near-duplicate (dHash) filtering; real footage (Makers District, 23 s WhatsApp video): 46 kept, 0 dropped |
| `gallery` stage | Makers District: 12 photos + 46 frames + 59 brochure pages, contact sheets, `index.html`; captions are citable source ids (unit test) |
| `conceptual` status | validated without a source, ranks between placeholder and estimated, purple in the viewer (unit test) |
| `build` stage (sample fixture) | 38 objects, 10,128 tris (trees excluded), raw GLB 904 KB; blender-asset-qa **pass** (0 errors; 49 warnings, all expected: tiled UV0 overlap, hidden faces, pool floor below grade, tree scale) |
| `export` stage | 904 KB → 146 KB (meshopt + quantisation + GPU instancing); Khronos validator 0 errors / 0 warnings; all 23 provenance nodes kept |
| `preview` stage | 2 stills; 25 meshes / 25 draw calls / 10.6 k tris; no console errors; scripted walk moved 4.2 m at 1.6 m eye height |
| `cinematic` stage | 240 frames, 1280×720, H.264, 8 s; about 35 s to render on CPU (SwiftShader) |
| Viewer (Phase 4, `docs/studio/VIEWER.md`) | orbit, walk (ground follow, wall collision with sliding), free fly, tour; Plan/A–D/Low/Fit views with eased moves; massing, masterplan (groups, outlines, orthophoto) and status display modes; building list, labels and a details panel with every fact's status and source; live link to the editor (saved edits by version polling, unsaved drafts over BroadcastChannel); compare with the footage from each frame's reconstructed camera (opacity, swipe, outline). Responsive: drawer + bottom sheet + touch joystick under 760 px. `studio/tests/viewer_nav.cjs` passes on desktop and iPhone 13 emulation, served and static, with no console errors (Makers District and the E2E project). |
| `webviewer` stage | static bundle in `export/web/` (Makers District: 141 files, 12 MB incl. 122 footage frames; 7 three.js files vendored); `index.cdn.html` variant with three.js from jsDelivr and the model as glTF JSON |
| `review` stage | viewer stills per group/close-up/context area (`renderShot` hook, `capture.cjs shots`), gallery `export/review/index.html` (A–H), accuracy report, ZIP with sha256 manifest, never the sources. Makers District: 43 stills, 78 gallery images, 336 files / 47 MB. Checked: gallery opens with no broken images (desktop + phone), ZIP hashes verified, E2E test |
| Architecture layer (Phase 5) | `architecture/<id>.json` facade skins (grid, tiles, bands) that cite registered references; `studio check` rejects confirmed/measured or unsourced skin facts, AI classes and unknown masses (unit test). Viewer option *Reference detail*, review section I, separate `export/site_detail.glb`. Makers District: 26 skins on 16 buildings (118 estimated, 37 conceptual facts); viewer navigation test passes with the layer present. Not checked: the static bundle with detail switched on (the browser check was blocked in this environment) |
| `geometry status` | changes one site-level fact's status (value untouched), validated and logged (unit test) |
| Server/API | create, upload, patch, run (async), status, events; traversal and private-folder requests return 404; Range requests return 206 |
| `detect` stage | Makers District: site frame from the SfM model (table plane, long axis = 1000 u), 122 cameras, 43,047 points, orthophoto (2 px/u), land/sea outline, 32 raw candidates. Keeps the frame when the SfM fingerprint is unchanged; refuses to move traced geometry if it changed. |
| Calibration (CLI, API, dashboard card) | model scale + one physical length → metres per unit, with history (unit tests). Uncalibrated geometry is labelled "u (uncalibrated)" in the build summary, report, viewer banner and editor; `build` converts a copy to metres only after calibration. |
| Massing specs (`masses`) | stacked plain masses with optional twist and taper; builder lofts them (E2E: twisted/stepped tower passes QA, top 102 u). |
| Geometry editor (`/web/editor.html`) | plan over the orthophoto; select, move, rotate, reshape, add/remove corners, heights/twist/taper per mass, statuses, groups, names; source frames with live reprojection; corrected / original / both layers; save (logged), reset, remove (spec kept in `buildings/removed/`). Checked with screenshots on Makers District; API covered by unit tests. |
| Trace files (`studio geometry <p> apply --file`) | an agent's tracing pass is a JSON file applied through the same validated, logged path as the editor; all-or-nothing (unit test). Optional `site_layers` block for roads/pools/landscape (validated, logged per layer; unit test). |
| `compare` stage | per-building sheets (4 best views, building tinted, others outlined) and 16 footage-vs-model overviews; buildings report (`docs/buildings_report.md`). Makers District: 18 buildings, every one visible in ≥ 51 frames. |
| `preview` named views | near-orthographic aerial plan (plain + labelled), four perspectives, a low view, provenance view, labelled perspective; selection with info panel. |
| Dashboard | project list; create form; per-category upload with progress; output selection; stage table with Run / Run all and live progress; links to the viewer, walk, provenance, GLB and report; preview images and video |

## Prototype (runs, but not production-grade)

| part | limitation | next step |
|---|---|---|
| `reconstruct` (SfM) | Makers District at 6 fps: 122 of 129 images registered, 43,047 points, 0.52 px, about 15 min on CPU. Glass towers stay sparse, so their footprints, twist and tops are read from frames as well as points. | Dense or multi-view-stereo reconstruction (needs a GPU), or a slow orbit video of the southern point. |
| Tracing | pass 1 of Makers District is agent-traced from point bands and checked in frame overlays; all values `estimated`. Curved plans (wavy tower), stacked/offset blocks and setbacks are drawn as plain masses and listed as simplifications. | Refine in the editor; promote values to `measured` only after calibration and a multi-frame check. |
| Building vocabulary | masses (prisms with twist/taper), plus the metre-project vocabulary: podium, tower, slabs, curtain-wall bays, balconies, parapet, plant screen | curved/waisted profiles (more than linear taper), villas/pitched roofs, when the references show them |
| Materials / look | flat PBR colours; fixed illustrative sun (not a solar study); real-time only | textures from photos; `stills` with Blender Cycles (CPU is slow here); sun from `geo` + date |
| Cinematic | one orbit path, real-time (SwiftShader) quality | keyframed camera paths in `scenes/`; Cycles or Unreal renders |
| Walk mode | ray-based collision, no stairs/doors/interiors; starts at the south edge or `scenes/walkthrough.json.start` | navmesh; entrances; per-building tours |
| Viewer on phones | works (tested in emulation, not on a physical phone); labels can overlap | test on real devices; label decluttering |
| Footage comparison | pose from SfM; lens distortion (1–2 px) not applied; only registered frames (122 of 129 for Makers District) | undistort the frames or apply k1 in a shader |
| Dashboard | no authentication; localhost only; no project delete/archive | auth, roles and a deployment target if it is used beyond one machine |

## Not implemented

| part | why |
|---|---|
| `unreal` stage | needs an Unreal Engine workstation (none here). The stage reports itself unavailable with that reason. The hand-off format (GLB with extras) is ready. |
| `stills` output (photoreal) | no GPU here; Cycles on CPU would take minutes per frame. Planned as a separate stage. |
| `interiors` output | by design, only from supplied floor plans. No stage yet, and the spec checker rejects interior keys in building specs. |
| DXF/DWG import | the bpy wheel has no DXF importer; export masterplans to PDF/PNG for now |

## Known caveats

- **Root and read-only files:** root can write to 0444 files, so `studio verify` (hashes) is the protection against changed originals.
- **Quantised heights:** meshopt quantisation moves vertex positions by up to a few mm (the viewer measured ground at −4 mm). This is fine for viewing but matters for measurement, so measure in `models/site.blend` or `site.raw.glb`, not in `export/site.glb`.
- **Plugins after a container restart:** `.claude/plugins` must be reinstalled in a fresh container by `tools/setup_all.sh`. The cloud environment's setup script does this.

See `ROADMAP.md` for the audit against the master prompt and the phase plan.
