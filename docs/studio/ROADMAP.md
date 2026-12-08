# Real Estate 3D Studio: audit (2026-12-08) and implementation roadmap

This answers the "master prompt" (Phase 1 audit) and sets the plan for phases 2–7. Statuses are as tested in this container: Linux, CPU only, no GPU, no Unreal. Details per component are in `STATUS.md`; the design is in `ARCHITECTURE.md`.

## 1. Existing architecture

```
studio/
  core/       project.py (workspace + isolation guard), sources.py (ingest, sha256 manifest, verify),
              facts.py (provenance statuses), schemas.py, pipeline.py (stage runner, status, events)
  stages/     frames → gallery → reconstruct → build → export → preview → cinematic → unreal
              each: TITLE, REQUIRES, available(p) -> (ok, reason), run(p, progress) -> result dict
  blender/    headless bpy scripts (site + building massing from JSON specs, QA gate)
  viewer/     three.js 0.170 viewer (orbit / walk / fly-through, provenance shading, inspect panel)
  web/        dashboard (create, upload, run stages, results)
  server.py   stdlib HTTP server + JSON API
  schema/     JSON Schemas for project, site, building, fact
  template/   new-project skeleton
projects/<slug>/   sources/ (read-only originals + manifest) · site.json · buildings/*.json · work/ ·
                   gallery/ · models/ · export/ · renders/ · videos/ · scenes/ · interiors/ · docs/ · logs/
```

Nothing in `studio/` knows about a particular development. Makers District is only data in `projects/makers-district/`. The only project-specific code path is the opt-in sample fixture used by the tests.

### The suggested folder structure and where it lives

| suggested | studio equivalent | note |
|---|---|---|
| sources/ | `sources/<category>/` | originals, 0444, sha256, original name, upload date, note |
| references/ | `gallery/` | downsized copies plus an index citing source ids |
| extracted-frames/ | `work/frames/<video>/` | `frames.json` keeps the kept/blurred/duplicate history |
| masterplan/ | `sources/masterplans/` + `site.json` | `site.json` is the placement authority |
| models/ | `models/` (`.blend`) and `work/sfm/` (SfM) | |
| scenes/ | `scenes/` | camera paths and the walkthrough start |
| textures/ | not yet | added when the photo-texture stage exists |
| renders/, videos/ | same | |
| reports/ | `docs/` (`facts_report.md`, `source_analysis.md`, …) | |
| exports/ | `export/` | optimised GLB |
| project-config/ | `project.json` | |

Folders keep their current names, so existing projects and tests keep working (rule 2: don't rebuild what works).

## 2. What is working (run and checked)

- **Workspaces and sources:**
  - multi-project workspaces with an isolation guard;
  - read-only originals with hashes and verify;
  - same-name or duplicate uploads refused or reported.
- **Provenance:**
  - five statuses: confirmed, measured, estimated, **conceptual** (new), placeholder;
  - `confirmed`/`measured` need a real source id;
  - the weakest status is stamped onto every object and carried into the GLB.
- **frames:**
  - extracts video frames;
  - drops blurred frames and **near-duplicates** (new, 9×8 dHash);
  - timestamps every kept frame.
- **gallery (new):** one browsable page of photos, frames and PDF pages, with contact sheets; every caption is a citable source id.
- **reconstruct:**
  - **On real footage now:** the Makers District WhatsApp video plus photos gave 51 of 58 images registered, 14.5 k points and 0.50 px error.
  - Finds the model's base plane automatically.
  - Renders top-down plan views (coloured by height or by point colour) for tracing.
- **build → export → preview → cinematic:** from JSON specs to a QA-gated Blender model, an optimised GLB that passes the Khronos validator, preview stills and an H.264 orbit (tested on the sample fixture).
- **Viewer:** orbit, walk with collision, fly-through, provenance colours (purple for conceptual), click-to-inspect.
- **Dashboard and API:** create, upload, run, live progress, results (now including the gallery).

## 3. What needs improvement (gaps against the master prompt)

| area | gap | phase |
|---|---|---|
| Reconstruction | Scale and alignment from control points (similarity transform), a footprint/height **trace tool** on the plan view, reprojection overlay of footprints onto frames, frames grouped by viewing direction (camera azimuth from SfM) | 3 |
| Geometry correction | UI to drag/edit footprints and heights; every edit logged as a decision with its status | 3 |
| Building vocabulary | twisted towers (per-floor rotation), curved and stepped massing, bridges and podium links | 3 |
| Viewer | free-fly mode, mobile touch walk and joystick, labels and info panels from `site.json`, massing and masterplan modes, camera bookmarks; mobile performance test | 4 |
| Visuals | photo-derived textures, sun from geo/date, Cycles stills on a GPU machine | 5 |
| Cinematics | keyframed camera paths in `scenes/`; video types (overview, masterplan explainer, walkthrough, building focus, investor, **9:16 reels at 1080×1920, 30 fps, 20–35 s** with captions and branding) | 6 |
| Higgsfield | a `higgsfield` stage that is opt-in and asks for credit approval (see §4) | 6 |
| Reports | a combined project report (known / estimated / missing) as HTML from facts and open questions | 2–3 |
| QA | texture checks, a mobile frame-time budget, an alignment-error metric | 3–5 |
| Platform | auth (only needed if used beyond one machine); delete or archive of projects | 7 |

## 4. Higgsfield: verified integration

Checked through the connected Higgsfield MCP server, not assumed:
- **Account:** Ultra plan with **3,010 credits**. No generation has been run; every generation spends credits and needs your OK.
- **Video models:**
  - `seedance_2_5` takes a start image, an end image, and image or video references;
  - `cinematic_studio_video` makes 5 or 10 s clips;
  - also `cinematic_studio_3_0`, `magi_2` and `marketing_studio_video`.
  - Cost estimates are available before running (`estimate_video_cost`).
- **Image models:** gpt_image_2_6, nano_banana, seedream, flux_2 and others. Also upscale, reframe (e.g. 16:9 → 9:16) and outpaint.
- **3D:** image-to-3D and multi-image-to-3D (incl. Meshy) and a scene builder. These produce **AI-guessed meshes**, so they are never used as project geometry.
- **Editing room, voices, audio:** usable for reel assembly and voice-over.
- **Automation:** the MCP tools are callable from this agent session. There is **no** Higgsfield API key in the repo or the server, so the studio server itself cannot call Higgsfield. A planned `higgsfield` stage would be agent-driven (Claude runs it), not a background job.

**Integration design (Phase 6):**
1. **Inputs:** our own verified renders (viewer or Blender frames), used as start and end frames, with a prompt that asks only for camera motion and atmosphere, e.g. "slow aerial push-in, golden hour".
2. **Outputs:** go to `videos/ai/<date>_<model>_<n>.mp4` with a manifest entry recording the prompt, model, seed, input frames, credits and **status `conceptual`**. Every frame carries a burned-in "AI-enhanced visualisation" label unless you decide otherwise.
3. **Separation:** AI output never goes back into `site.json`, buildings or the GLB.
4. **Reels:** use Higgsfield only for atmosphere shots. Masterplan, positions and heights always come from the verified model.

## 5. Blender, three.js and Unreal resources

| resource | state |
|---|---|
| Blender | bpy 5.3.0 wheel in `.venv-blender` (headless). 29 `blender-*` skills installed. Rendering is EEVEE/Workbench in practice; Cycles works but is CPU-only here. |
| three.js | 0.170.0 in `node_modules`, Playwright Chromium (SwiftShader) for headless preview and tests; 24 `threejs-*` skills plus the threejs-webgl plugin |
| GLB tools | gltf-transform 4.5.1 and the Khronos gltf-validator (`tools/gltf`) |
| SfM | pycolmap 4.2.1, OpenCV, CPU |
| Unreal | **not installed**, no GPU, no user machine attached. The Unreal skills and plugin are installed for later. The `unreal` stage reports itself unavailable, and nothing depends on it. |
| GPU | none. Photoreal Cycles or Unreal work needs a GPU workstation or a rented GPU (Higgsfield offers GPU rental; not evaluated, needs approval). |

## 6. Step-by-step plan

Each step is tested before the next one starts. Steps marked *blocked* wait on inputs listed in `projects/makers-district/docs/open_questions.md`.

| phase | step | deliverable | test |
|---|---|---|---|
| 1 Audit | done | this document | – |
| 2 Source analysis | done | `gallery` stage, Makers District `source_analysis.md`, SfM plan views | unit test for the gallery and dedupe; SfM run on real footage |
| 3 Reconstruction | 3.1 frames grouped by direction | `work/sfm/views.json` and a gallery section per azimuth sector | each group's cameras within its sector |
| | 3.2 trace tool | dashboard page: plan-view underlay, draw polygons, set height, status and source → `site.json`/`buildings` | round-trip through the schema; `studio check` passes |
| | 3.3 scale and align (*blocked: scale or masterplan*) | `align` stage: control points → similarity transform; residual → `tolerance_m` | synthetic known transform recovered within 1 % |
| | 3.4 reprojection QA | footprint overlays on frames | misfit report per building |
| | 3.5 new building forms | twisted, stepped and curved masses | blender-asset-qa pass |
| | 3.6 Makers District massing | build, export and preview of plain masses, status-coloured | QA + validator + viewer smoke test |
| 4 Viewer | fly mode, mobile touch, labels and info, massing/masterplan/provenance modes, bookmarks | viewer update | Playwright desktop and mobile-emulation tests, frame-time budget |
| 5 Architectural reference & photoreal | 5.1 reference collection + per-group plan (done for Makers District, awaiting approval) | `projects/<slug>/docs/phase5_reference_collection.md`, `phase5_architectural_plan.md` | each element classed: supported by references / estimated / conceptual AI |
| | 5.2 architecture layer (*proposed, not built*): `architecture/<id>.json` skins (bands, fins, grids, podium screens) citing sources, separate `ARCH_*` objects and a second export | | `check` rejects confirmed or unsourced skins; verified GLB unchanged |
| | 5.3 look-dev: PBR, sun from geo/date; GPU stills later | | |
| 6 Cinematics | camera-path engine; video presets incl. 9:16 reels with captions and branding; opt-in Higgsfield stage | `videos/` | duration, resolution and fps checks; label present on AI footage |
| 7 Platform | second, empty test project run end to end; combined report; delete/archive | | the-grounds and a new project pass `check` with no Makers District code paths |

## 7. Decisions recorded

- **`conceptual` status:**
  - Added for brochure or marketing detail that is illustrative.
  - Ranks between `placeholder` and `estimated`, and needs no source.
  - Shown in purple.
- **Per-camera SfM folders:** mixing photo and video intrinsics in one camera broke the solve (0 models). With one folder per camera, 51 of 58 images registered.
- **Plan views drop points below the base plane:** these are reflections in glossy water and acrylic.
- **Higgsfield output is kept outside the geometry pipeline**, with status `conceptual`.
- **Folder names are not renamed** to the suggested structure; they are mapped in §1.
- **Phase 5 architecture detail is a separate layer.** Facade skins never alter `buildings/` or `site.json`. Developer renders and sales-model detail carry `conceptual` (the brochure disclaims itself), and so do counts read off renders, with the count noted as estimated. As-built architect photos can support `estimated`. AI enhancement stays in labelled presentation outputs only.
