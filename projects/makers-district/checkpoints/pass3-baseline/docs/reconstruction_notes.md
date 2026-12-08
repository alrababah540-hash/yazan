# Reconstruction notes: pass 1 (Phase 3)

2026-12-08. Agent tracing pass over the SfM reconstruction of the physical model. **All geometry is in model units (u), uncalibrated**: 1000 u = the long side of the modelled area. Positions and proportions are relative; nothing here is in metres until a calibration is entered (dashboard → Scale and geometry).

## Inputs

- SfM at 6 fps: 122 of 129 images registered (117 video frames + 12 photos, 7 not registered), 43,047 points, 0.52 px mean reprojection error.
- Site frame: `models/reconstruction/site_frame.json` (origin = table centre, +X = table long axis, +Y across; **not** compass directions).
- Orthophoto `renders/ortho.jpg`; land/sea outline from the painted water (site.json boundary, `measured`, tolerance 2 u).

## Method

1. Raw candidates (`detected.json`, 32 clusters) were seeded as B01–B32, then replaced by this pass.
2. Each building was traced from the SfM points in 15–30 u height bands (footprint extents P3–P97 per band; podium = where the band is wider than the tower above), its top from the 97th–99th percentile of its points.
3. Identification and grouping were checked on frame contact sheets with the candidate poles projected into them, and on the photos.
4. The pass is the trace file `models/reconstruction/trace_pass1.json`, applied with `studio geometry makers-district apply` (validated, logged in `docs/geometry_log.jsonl`), then frozen as the "original reconstruction" layer (`models/reconstruction/reconstructed.json`). Corrections made in the editor go on top and can be reset to it.
5. Merged or spurious candidates (fragments of the same tower, landscape clusters) were removed; their seeded specs are kept in `buildings/removed/`.
6. Check: `studio run makers-district compare`. Every building sits on its footage in the 4 views of `renders/compare/<id>.jpg`.

## Buildings (18)

| id | name | what it is | top (u) | frames that see it |
|---|---|---|---|---|
| W01 | — | blue-lit tower on a podium | 171 | 51 |
| W02 | — | white grid-facade tower on a podium | 168 | 59 |
| W03 | — | white grid-facade tower on a podium (roof pool seen in frames) | 167 | 69 |
| W04 | Sunstone (estimated) | stepped slab building: lower slab + taller slab | 141 | 78 |
| W05 | — | purple-lit tower (setbacks seen in frames are not modelled) | 142 | 89 |
| P01 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 88 | 83 |
| P02 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 104 | 82 |
| P03 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 78 | 85 |
| P04 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 97 | 87 |
| P05 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 74 | 90 |
| P06 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 90 | 91 |
| P07 | — | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | 65 | 95 |
| S01 | — | shared podium of the twin twisted towers | 36 | 97 |
| S02 | — | tall twisted tower (taller of the twin towers) | 228 | 87 |
| S03 | — | second twisted tower (lower of the twin towers) | 168 | 95 |
| S04 | — | podium of the stacked and wavy towers | 30 | 119 |
| S05 | — | gold-lit stacked tower | 182 | 121 |
| S06 | — | wavy-facade tower | 138 | 120 |

Groups: **Waterfront** (towers along the +Y water edge), **Pixel** (zone name from brochure p9; the individual buildings are unnamed in the sources), **Southern point** (+X end).

## Sunstone

W04 is labelled Sunstone with `name_status: estimated`: a visual match between `model_photo_2000.jpg` and brochure p3 (lower slab with roof pool + taller slab). It stays estimated until you confirm it. The brochure's floor plans are conceptual ("draft schematic … not to scale") and are **not** used: no interiors are modelled.

## Simplifications (stated, not hidden)

- Every building is a plain mass: no facades, balconies, setbacks or lighting.
- Twin twisted towers (S02, S03): twist of 30° is a **visual estimate**; glass gives too few points to measure it, and the direction is not verified.
- Pass 1 drew the wavy tower (S06) as a straight slab and the stacked tower (S05) as one mass; pass 2 refines both (below). W04: the twin slabs joined at the top are one slab.
- Podiums (S01, S04 and the waterfront podiums) are extents of the low point bands; their edges are approximate.

## Not modelled (incomplete coverage)

Low-rise elements are visible but not traced in this pass: beach clubs and cabanas, the ring pier, breakwaters, the mosque and low buildings in the Pixel cluster, roads, parks and landscape, the north basin loops. See `open_questions.md`.

# Pass 2 (Phase 4)

2026-12-08. Trace file `models/reconstruction/trace_pass2.json`, applied and frozen as the new "original reconstruction" snapshot. Still **model units, uncalibrated**, all values `estimated`.

| id | change | evidence |
|---|---|---|
| S05 | stacked tower as 4 blocks with 3 recessed bands between them (base 30 u → top 182 u; blocks 57/23/27/29 u, recesses 6/6/4 u; recess core ≈ 74 % of the block width) | `model_photo_2009.jpg` (band heights read on the photo, scaled to the SfM top) and the SfM point bands |
| S06 | curved slab: centreline = quadratic fit to the SfM points between 40 and 140 u (bows ≈ 8–10 u over 115 u), half-thickness 18 u | SfM points; frames of the southern point |
| W05 | unchanged geometry; note states that the shifted stacked blocks visible in `model_photo_2001.jpg` are **not modelled** because that photo is not registered in the reconstruction | photo 2001 (unregistered) |
| P01–P07 | unchanged geometry; notes corrected: the Pixel towers are straight prisms | `model_photo_2003.jpg`, `model_photo_2004.jpg` |
| all twisted masses | smoother lofting (one ring per 2° of twist instead of 6°); masses above the ground get a bottom face | builder change, QA pass |

Still simplified: S05's rounded-triangle plan and small lateral block offsets (drawn as rectangles, stacked straight); S06's waist (the curve is in plan only, constant section with height); the twist angle and direction of S02/S03. No facade, balcony or lighting detail is modelled on any tower.

The interactive viewer's Compare mode (`/viewer/?project=makers-district`, select a building, "Compare with footage") draws these masses over every registered frame and is the quickest check of pass 2.

# Pass 3 (Phase 3 refinement)

Trace: `models/reconstruction/trace_pass3.json` (+ `trace_pass3b.json`, the pontoon fix), applied with
`studio geometry makers-district apply` into the corrected layer. Every change is in `docs/geometry_log.jsonl`
(before/after per building, and per site layer as `site:<layer>`). The reconstruction snapshot
`models/reconstruction/reconstructed.json` was **not** re-taken and is unchanged (sha1 b68b2ffa…). Everything
is still in uncalibrated model units and every new fact is `estimated`.

Before-state for comparison: `renders/before_pass3/` (site.json, specs, views, compare sheets, report).
Before/after sheets: `renders/pass3_before_after/` (see its README).

## Methods used

- **Roof-corner back-projection**: roof corners picked in a registered frame and intersected with the plane z = top
  (camera rays from `cameras.json`). Gives the roof plan where the roof is visible.
- **Silhouette fitting**: left/right edges of a building read at fixed image rows in 3–4 registered frames
  (zoomed, gridded crops), then the shape parameters fitted (Nelder–Mead) to minimise the pixel RMS between those
  marks and the model's projected silhouette.
- **Shaded test renders**: candidate shapes drawn filled and lit over the footage, to judge what silhouettes cannot
  (twist direction).
- **Point-cloud check**: the 97th-percentile SfM height inside each footprint against the modelled top, and the
  point extents around each footprint.
- **Orthophoto tracing** of base-plane elements (`renders/ortho.jpg`, 2 px/u). Towers lean in the mosaic, so it
  is used only for things at ground/water level.

## Changes

| element | before (pass 2) | after (pass 3) | evidence | remaining uncertainty |
|---|---|---|---|---|
| S02 | 64×48 rectangle, top 228, twist +30 | triangular plan (rounded corners not modelled), top 225, twist **−35°** | roof corners in 070 back-projected at z 225; size/offset fitted to 4 frames (8.4 px RMS); shaded tests in 070/012/103 | twist magnitude −30…−45 (silhouettes are flat in twist); corner rounding |
| S03 | 52×46 rectangle, twist +30 | triangular plan, top 168, twist **+90°** (opposite hand to S02) | roof corners in 063 back-projected at z 168; shaded tests in 077/104/043/120 | twist +75…+110 |
| S05 | 62×94 rectangle blocks | **rounded-triangle** blocks (sides 111/94/92 u, corner r 7) and recesses at 74 % | silhouette fit in 6 frames, 3 px RMS | small lateral offsets between blocks visible, not modelled |
| S06 | C-curved slab 36 u thick, 115 u long | **S-wave** slab (cubic centreline) 23 u thick, 92 u long, top 138 | silhouette fit in 012/031/052/073: 3.2 px RMS (was 11 px) | waist tested (stacked masses ±10–20 %) and **not measurable**: not modelled; rising curved roof end not modelled |
| W05 | one mass | unchanged | shifted blocks visible in 052/064, but offsets ≈2–4 px and lower floors hidden; point bands shift ≤3 u (noise level) | block offsets cannot be reconstructed reliably from this footage |
| W01–W04, P01–P07, S01, S04 | — | unchanged | SfM top within 4 u of every modelled top; P-cluster SfM extents are polluted by neighbours, and the current footprints fit the footage better than the point extents (checked in 4 frames each) | heights ±5 u; P towers' stepped blocks |
| L01, L02 (new) | — | two low-rise beach buildings (group "Waterfront low-rise"), heights 10 and 7 u | orthophoto outline; SfM 90th–97th percentile heights (few points) | heights ±3 u; terraces/canopies and L02's deck pool not modelled |

## Site context layers (new, all `estimated`)

- **Pools** (5): water colour segmentation of the orthophoto (`landcover.json`); sea pixels at the table edge and a
  pool inside a podium footprint were rejected. **Canal**: half-ellipse 85×96 u with straight legs, 15 u wide
  (tolerance ≈5 u), drawn as a pool.
- **Lawns** (7) and **planting** (3, tree clusters in the S01 garden): green segmentation minus building footprints.
- **Roads** (4, west loop only): R1 main curved avenue (18 u), R2 north road (partial), R3 cross road, R4 spine.
  The roads in the middle and south of the mosaic are too ghosted to trace and are not drawn.
- **Ring pier** (two half-rings, radii 13–19 u) + link walkway; **breakwaters** N/E/S as flat 7–10 u bands
  (crest height not measured); **marina pontoons** A/B (spine + arms).
- Not traced: trees (individual), beach furniture, the low buildings of the Pixel cluster (mosque etc.), podium
  pools, the road ring around the canal.

## Tools

`studio.core.geometry.save_site_layers` (new): adds/replaces site-level items by id (`{"id": X, "remove": true}`
removes one), validated against the site schema and provenance rules, logged as `site:<layer>`. `apply_trace`
accepts a `site_layers` block, validated before anything is written.
