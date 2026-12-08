# Reconstruction from model footage: model units, calibration, tracing and corrections

This applies to any project that only has photos or video of a physical scale model. The workflow is generic; Makers District was the first project to use it.

## Pipeline

```
frames → gallery → reconstruct → detect → (trace / correct in the editor) → build → compare → export → preview
```

| stage | what it does | outputs |
|---|---|---|
| `frames` | Samples the video at `project.json` `pipeline.frames_fps` (default 2), then drops blurred and duplicate frames. | `work/frames/<video>/` |
| `reconstruct` | Structure-from-motion with pycolmap (CPU): camera poses and a sparse point cloud, in an arbitrary frame. | `work/sfm/` |
| `detect` | Computes the **site frame**, the cameras in that frame, an orthophoto of the table and the raw building candidates. | `models/reconstruction/*.json`, `renders/ortho.jpg`, `renders/views/` |
| `build` | Builds plain masses in Blender from `site.json` and `buildings/*.json`, then runs the QA gate. | `models/site.blend`, `models/site.raw.glb` |
| `compare` | Projects the massing into every registered frame, makes footage-vs-model comparison images and writes the buildings report. | `renders/compare/`, `docs/buildings_report.md` |
| `preview` | Renders an aerial top-down view (plain and labelled), four perspectives, a low view and a provenance view. | `renders/model_*.png` |

## Site frame and model units

A reconstruction has no real scale or orientation. The `detect` stage fixes the site frame once:

- **Origin and vertical:** the origin is the centre of the model's base plane (the table), with z = 0 on that plane and +Z up.
- **Horizontal axes:** +X is the table's long axis and +Y runs across it.
  - These axes are **not compass directions**.
  - North is unknown until `project.json` `geo.true_north_deg` is set from a masterplan.
- **Units:** the base plane's long side measures **1000 model units (u)**.
  - `site.json` and the building specs carry `"units": "model_units"`.
  - Positions and proportions are relative to each other; sizes in metres are unknown.

If the reconstruction is re-run, the site frame is kept when the SfM model is the same (checked by fingerprint). If the model changed and buildings have already been traced, `detect` stops rather than silently moving the geometry.

## Calibration (dashboard → Scale and geometry)

Formula: `metres_per_unit = measured length (m) × model scale denominator / the same length in u`.

**References.** Either measure two points in the editor (**Measure** button) and enter the real model distance between them, or use the modelled area's long side (≈1000 u, ±2 %).

**Where it is stored.** The calibration goes in `project.json` `calibration`, with a history of every change.

**What it changes.**
- It never rewrites geometry. When calibrated, the `build` stage converts a copy of the specs to metres (`work/build_input/`).
- The reports and viewer show metres only after calibration. Before that, everything is labelled "u (uncalibrated)".

## Geometry layers

| layer | file | edited by |
|---|---|---|
| raw candidates | `models/reconstruction/detected.json` | nobody. These are point clusters above the base plane, and merged neighbours are common. |
| original reconstruction | `models/reconstruction/reconstructed.json` | a snapshot frozen at the end of a reconstruction pass (`geometry.snapshot`) |
| corrected (the authority) | `site.json` + `buildings/*.json` | the editor (or an agent through `studio.core.geometry.save_building`) |

Every save and reset is appended to `docs/geometry_log.jsonl` (before, after, note, who, time). **Reset** restores a building from the original reconstruction.

## Building specs: masses

A building is a list of plain masses. Each mass has a footprint polygon (curves are drawn with many vertices), a base and a height. Optional fields:

- `twist_deg`: rotation from base to top, about the footprint centroid;
- `top_scale`: a taper.

A mass implies no facade, window or balcony detail. Every value is a fact with a status:

| status | meaning for footage-only projects |
|---|---|
| `estimated` | default for traced geometry and for heights read from sparse points |
| `measured` | read from the reconstruction **and** checked against several frames, with a source (the video id) and a `tolerance` in u |
| `confirmed` | not possible from footage alone: needs a drawing or a developer figure |

Building names come from the sources only. A visual match (e.g. a brochure render) stays `name_status: estimated` until the user confirms it.

## Editor (`/web/editor.html?project=<slug>`)

**Plan view.** It shows the orthophoto, the points and the candidates, with a layer switch: corrected, original reconstruction, or both.

**Editing a building.** Select a building, then:
- drag it to move it;
- drag the round handle to rotate it;
- drag corners to reshape the footprint;
- Shift-click an edge to add a corner, Alt-click a corner to delete one.

**Properties.** Height, twist, taper and status per mass, plus name, group and completeness.

**Source frames.** The frames that see the building best are shown with the model projected onto them, updated live while you edit. Fixing the geometry is a matter of making the outline sit on the building in every frame.

**Saving.** Save requires a note; Reset goes back to the original reconstruction; Remove takes a spurious building out (its spec is kept in `buildings/removed/`, and the change is logged). Re-run `build`, `compare` and `preview` afterwards.

## Agent tracing passes (trace files)

An agent's tracing pass is written as a trace file and applied through the same validated, logged path as the editor:

```
python3 -m studio geometry <slug> apply --file models/reconstruction/trace_pass1.json
python3 -m studio geometry <slug> snapshot        # freeze the pass as the "original reconstruction" layer
python3 -m studio geometry <slug> remove --ids B03 --note "merged into W02"
```

A trace file is `{"note", "remove": [ids], "groups": [{id, note}], "buildings": [{"site_entry", "spec", "note"}]}`. Every building is validated before anything is written, so a trace with one bad fact changes nothing. Keep the trace file in the project as the record of how the pass was made.

Site-level context (roads, pools, water, landscape, trees) goes in an optional `"site_layers": {"<layer>": [items]}` block: items are added or replaced by `id`, and `{"id": X, "remove": true}` removes one. Layers are validated against the site schema and the provenance rules together with the buildings, and logged per layer as `site:<layer>` (`studio.core.geometry.save_site_layers`). Refinement passes after the first are applied **without** `snapshot`, so the original reconstruction layer stays as delivered.

Tools that help an agent trace (point bands, footprint extents per height band, frame contact sheets with candidate poles) are ordinary scripts over `points.json`, `detected.json` and `cameras.json`; the compare stage is the check: every building must sit on the footage in all of its sheet's views.

Makers District has two passes: `trace_pass1.json` (Phase 3) and `trace_pass2.json` (Phase 4: S05 as stacked blocks and recesses from photo 2009, S06 as a curved slab fitted to its points, smoother twist, corrected notes). Pass 2 is the current "original reconstruction" snapshot.

## Checking in the viewer

The interactive viewer (`/viewer/?project=<slug>`, see `VIEWER.md`) follows the editor live and can draw the model over any registered frame (Compare). Use it to check a correction from eye level and from every source camera before saving.

## Compare sheets and the buildings report

- `renders/compare/<id>.jpg`: the 4 best views with different azimuths; the building is tinted yellow, the rest outlined.
- `renders/compare/overview_NN.jpg`: footage next to the overlay (all buildings tinted by status), one per view sector plus photos.
- `docs/buildings_report.md`: per building, its name (or "unnamed"), what it is, group, weakest status, footprint/height/twist statuses, completeness, top in u (and m once calibrated), frames that see it, and the simplifications declared in its fact notes ("drawn as …", "… not modelled").

## Limits (state them; do not hide them)

- **Glass and acrylic towers give few SfM points.** Their footprints and heights rest on frame comparison as well as points.
- **Tall buildings lean in the orthophoto,** because it is a projection onto the base plane. Use it for the ground (roads, water, beach), not for roof outlines.
- **Twist and taper** are read from outlines at several heights and checked in frames. They stay `estimated`.
- **Only what the footage shows can be traced.** Unseen backs of buildings are completed as the simplest consistent mass, and the building is marked `partial`.

## Checkpoints

```
python3 -m studio geometry <slug> checkpoint --name pass3-baseline --note "why"
python3 -m studio geometry <slug> checkpoints          # list + verify every file against its sha256
```

A checkpoint copies `site.json`, `project.json`, `buildings/*.json`, `export/site.glb`, the original reconstruction
snapshot, the trace files, the QA/build stats, the geometry change log and the reports into
`checkpoints/<name>/` with `CHECKPOINT.json` (sha256 per file). It never overwrites an existing checkpoint and
changes nothing else. Checkpoints are tracked in git (small). To restore: copy `site.json` and `buildings/` back,
or apply them as a trace, then run `build` and `export`.
