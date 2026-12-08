# Interactive viewer

`studio/viewer/` is the project-independent three.js viewer. It reads one project's `export/site.glb` and the facts behind it, and works the same for every development. Nothing in it names a project.

```
/viewer/?project=<slug>                 served by `python3 -m studio serve` (live: follows saved edits and editor drafts)
projects/<slug>/export/web/index.html   static snapshot from `studio run <slug> webviewer` (any static web host)
```

## Files

| file | does |
|---|---|
| `viewer/index.html`, `viewer.css` | layout: header, tools panel, building panel, touch controls, compare bar. ≤ 760 px wide: the tools become a drawer (☰) and the building panel a bottom sheet |
| `viewer/viewer.js` | scene, materials, display modes, labels, selection/info, live link, compare mode, the `window.__studio` hooks |
| `viewer/nav.js` | `FirstPerson`: walk (ground follow, wall collision with sliding) and free fly; mouse/keyboard and touch joystick |
| `viewer/footage.js` | camera pose from `cameras.json` (OpenCV R, t, K → three.js), visibility ranking of source frames per building |
| `web/massing.js` | the massing maths shared with the geometry editor: facts → world masses → lofted rings (2° per ring for twist) |

## Data

`GET /api/projects/<slug>/viewer-data` (`studio.core.geometry.viewer_data`): project name and status, units and calibration (`describe`, `metres_per_unit`), groups, a `version`, and per building `{id, name, name_status, group, completeness, status (weakest), revision, edited, description, entry, spec, masses}`, plus the registered source cameras and the orthophoto for model-unit projects. `GET /api/projects/<slug>/geometry/version` is the cheap poll (sha1 of `site.json` + `buildings/*.json`).

Every number shown in the info panel comes from the facts and carries its status dot. Uncalibrated projects show "u" and a banner everywhere; the viewer never converts model units to metres by itself.

## Navigation

| mode | desktop | touch |
|---|---|---|
| Orbit | drag rotate, right-drag/Shift-drag pan, wheel zoom (towards the cursor), click select, double-click ground: walk from there | one finger rotate, two fingers pinch/pan, tap select |
| Walk | drag to look, WASD/arrows, Shift runs; eye height and speed from `project.json` viewer settings (model units: relative to the site size) | drag to look, joystick to move |
| Fly | as walk plus E/Space up, Q/C down, wheel changes speed | joystick + ▲/▼ |
| Tour | the deterministic path the `cinematic` stage renders | same |

Views: Plan (near-orthographic aerial, 5° lens from far away so towers lean ≤ 2.5°), A–D perspectives, Low, Fit (frames the whole site in the space between the panels). Camera moves are eased; Esc leaves walk/fly or compare.

## Display modes

- **Massing**: the GLB materials.
- **Masterplan**: plan view, colour per group, outlines, the footage orthophoto on the ground, labels on.
- **Status**: every element in the colour of the weakest status of the facts it is made from (confirmed, measured, estimated, conceptual, placeholder). Conceptual elements remain separate objects and are never merged with verified geometry.

**Reference detail** (checkbox, `?detail=1`, `renderShot({detail: true})`): the architecture layer from `architecture/*.json` (see `ARCHITECTURE.md` §9), built in `skins.js` as separate `ARCH_<building>_<skin>` objects that follow the masses (including twist and taper). They are never pickable, are hidden in the Masterplan and Status modes, and are never part of `site.glb`. `__studio.exportDetail()` (used by `capture.cjs detailglb`) writes them on their own as `export/site_detail.glb`.

## Building selection

Click a building, its label or a list entry. The Details tab shows: name and its source/status (e.g. Sunstone, *estimated*), group, completeness, description, a table of masses (base, height, top, twist with status dots), the simplifications declared in the fact notes ("drawn as …", "not modelled"), and all facts with their sources. Actions: Frame, Compare with footage, Walk nearby, Edit geometry (opens the editor on that building).

## Live link to the geometry editor

- **Saved edits:** the viewer polls the version every 2.5 s; on change it reloads the facts and rebuilds the changed buildings in JS from the facts (badge "data" in `state().live`), so a save appears without rebuilding the GLB. Re-run `build`/`export` to update the GLB itself.
- **Unsaved drafts:** the editor posts every edit on `BroadcastChannel('studio-geometry:<slug>')` (debounced 60 ms). The viewer draws the draft in blue with the badge "Unsaved draft from the editor"; Revert/Save in the editor clears it. Selection is shared both ways; `?follow=0` stops the viewer following the editor's selection. Both pages must be open in the same browser.

## Comparing with the footage

Compare puts the 3D camera exactly where a registered frame was taken (pose and focal length from `cameras.json`, principal point applied; lens distortion of about 1–2 px is not) and draws the model over the original image. Controls: model opacity, swipe divider, outline only, ground on/off, previous/next (←/→), thumbnail strip. With a building selected, frames are ordered by how well they see it (≥ 60 % of its corners in view), spread over azimuth. Projects without registered cameras say so instead.

## Static bundle (`webviewer` stage)

`studio run <slug> webviewer` writes `export/web/` (git-ignored): the viewer modules, only the three.js files they import (followed through the imports), the GLB, `data/viewer-data.json`, the orthophoto, the footage frames and the tour path. `index.html` uses the vendored three.js; `index.cdn.html` loads three.js from jsDelivr (pinned to the installed version) and the model from `export/site.gltf.json` (the same GLB as glTF JSON with the buffer embedded), for hosts that serve neither `.glb` nor arbitrary scripts. The bundle is a read-only snapshot: header badge "Snapshot", no editor links, no polling.

## Hooks (`window.__studio`)

Used by the `preview`/`review`/`cinematic` stages and the tests: `ready, duration, fps, renderAt, renderStill, renderView, renderShot, render, buildings, selectBuilding, setLabels, units, setMode, setView, setDisplay, setShade, state, stats, openCompare, closeCompare, compareNext, cameras, reloadData, data, applyDraft, fpStep, teleport, walkTest, setDetail, detail, exportDetail`. `?capture=1` hides the UI for stills and videos.

## Tests

- `studio/tests/viewer_nav.cjs <url> [shots]`: headless Chromium, desktop 1440×900 and iPhone 13 emulation. Checks selection and the info panel, label click, the three display modes, views, walk (scripted and real keys), fly, tour, compare (open, next, swipe/outline, close) when the project has cameras, an editor-style draft rebuild, and on the phone the drawer, walk with the touch joystick and the bottom sheet. Fails on any console error.
- The E2E test runs it against the served viewer and the static bundle of a model-unit test project; it was also run against Makers District (served, static, and the CDN variant).

## Limits

- Real-time massing, not photoreal: flat materials, a fixed illustrative sun, no facades unless the sources specify them.
- Walk collision is ray-based against the masses; no stairs, doors or interiors.
- On phones, label overlap is not resolved (labels can be switched off).
