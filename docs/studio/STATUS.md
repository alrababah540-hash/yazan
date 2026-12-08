# Real Estate 3D Studio: what works vs what is still a prototype

Status as of 2026-12-08, version 0.1.0. "Tested" means it was run here, in a Linux container with no GPU, and the result was checked. Re-run everything with `STUDIO_E2E=1 python3 -m unittest studio.tests.test_studio` (13 tests).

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
| Viewer | orbit, walk (ground follow; wall collision stopped at the podium face, 26.65 m of 27 m, so the 0.35 m radius was honoured), fly-through, provenance shading, click-to-inspect panel |
| Server/API | create, upload, patch, run (async), status, events; traversal and private-folder requests return 404; Range requests return 206 |
| Dashboard | project list; create form; per-category upload with progress; output selection; stage table with Run / Run all and live progress; links to the viewer, walk, provenance, GLB and report; preview images and video |

## Prototype (runs, but not production-grade)

| part | limitation | next step |
|---|---|---|
| `reconstruct` (SfM) | **Real footage** (Makers District model, video + photos): 51 of 58 images registered, 14,510 points, 0.50 px; base plane found and top-down plan views rendered. Output is still in an arbitrary frame and scale and is **not** turned into facts. Glass towers are sparse. | Set the scale from a known model dimension × `model_scale`, align to masterplan control points (similarity transform), and read positions/heights as `measured` facts with `tolerance_m`. |
| Writing `site.json` / `buildings/*.json` | done by hand (or by an agent reading the sources); there is no editor UI | a masterplan tracing tool: PDF/image underlay, click polygons, assign sources |
| Building vocabulary | rectangular or polygonal prisms: podium, tower, slabs, curtain-wall bays, balconies, parapet, plant screen; massing-only mode | villas/pitched roofs, setbacks, curved facades, shading fins, when the references show them |
| Materials / look | flat PBR colours; fixed illustrative sun (not a solar study); real-time only | textures from photos; `stills` with Blender Cycles (CPU is slow here); sun from `geo` + date |
| Cinematic | one orbit path, real-time (SwiftShader) quality | keyframed camera paths in `scenes/`; Cycles or Unreal renders |
| Walk mode | ray-based collision, no stairs/doors/interiors; starts at the south edge or `scenes/walkthrough.json.start` | navmesh; entrances; per-building tours |
| Dashboard | no authentication; localhost only; no fact editor; no delete/archive | auth, roles and a deployment target if it is used beyond one machine |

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
