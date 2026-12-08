# Phase 5: reference-supported massing refinements (review, 2026-12-08)

The user approved three massing refinements, provided the references support them: W04 (Sunstone) twin slabs, the Pixel
stepped plaza boxes, and the W05 (The Artery) offset blocks. Before any change, each one was checked against the only
source that gives positions and sizes in model units: the SfM point cloud of the sales-model video
(`models/reconstruction/points.json`, 41,027 points, site frame). Photos and renders show that the forms exist, but they
have no scale and no camera, so they cannot give dimensions.

**Result: no massing was changed.** None of the three can be measured above the noise level of the point cloud (about
3–4 u). Changing `buildings/*.json` anyway would mean drawing a shape the evidence doesn't fix, which the project rules forbid.
`site.glb` and checkpoint `pass3-baseline` are unchanged. The only edit was W05's name (see below).

## W04 Sunstone: two slabs under one crown

- **What the references show:** model photo 2000 and brochure p3 show the tall part as two slabs side by side, separated by
  a dark vertical recess, under one shared crown.
- **What the SfM gives:** points near the north face above the podium (z 82–150, n = 702):

| model of the north face | sum of squared residuals |
|---|---|
| one flat face | 14,332 |
| straight face, rotated 3.1° | 12,287 |
| best two-slab step (split at x = +24 u, offset 4.5 u) | 11,591 |

- **Conclusion:** the step improves the fit by only 6 % over a slightly rotated face. Its 4.5 u offset is the same size
  as the point scatter (σ ≈ 4.4 u, curved balconies), and the split position moves from x = −20 to +24 depending on the
  statistic used. The heights of the west and east halves differ by 3 u, which is also within noise. **Not applied.**
  The current single slab stays (`estimated`).

## Pixel P01–P07: stepped boxes on the plaza side

- **What the references show:** the as-built photos (`references/archdaily_pixel_jwallis_10.jpg`, 20, 33, 37) and MVRDV
  diagram 04 show cascades of single-apartment cubes stepping down from each tower toward the plaza. Each cube is about
  one storey and one bay, roughly 4 u in the model.
- **What the SfM gives:** 693 points stand above the ground (z > 6) between the towers and outside their footprints, so
  there **is** low-rise volume in the plaza, mostly 20–40 u high. Per tower, points within 28 u of the plaza face, in 7 u
  bands moving away from the face (n, then 90th-percentile height in u):

| tower | 0–7 u | 7–14 u | 14–21 u | 21–28 u |
|---|---|---|---|---|
| P01 | 22, 27 | 20, 25 | 9, 37 | 7, 19 |
| P02 | 10, 72 | 9, 113 | 4, 55 | 8, 91 |
| P03 | 26, 28 | 41, 21 | 21, 43 | 12, 12 |
| P04 | 13, 22 | 15, 34 | 5, 23 | 16, 32 |
| P05 | 11, 40 | 7, 37 | 9, 29 | 11, 15 |
| P06 | 7, 43 | 15, 23 | 11, 21 | 12, 28 |
| P07 | 18, 37 | 12, 67 | 12, 57 | 10, 35 |

- **Conclusion:** the bands hold 4–41 points each. The heights don't step down consistently away from the towers. P02
  and P07 are mixed with points from the neighbouring towers. Only P03 steps down roughly (28 → 21 → 12). The cascades can't be
  traced, and an envelope box would invent their shape. **Not applied.** The open question records that the plaza holds
  low-rise volume the model doesn't show.

## W05 The Artery: offset stacked blocks

- **Already examined in pass 3:** the offsets are 2–4 px in the registered frames, and the SfM height bands shift by at
  most about 3 u (noise level).
- **The official render** (`references/imkan_the_artery_hero.jpg`) shows the stacking clearly. A render has no scale or
  camera, though, and the rules keep render-derived (conceptual) shape out of the verified massing. **Not applied.**
- **Name:** W05 = The Artery was confirmed by the user on 2026-12-08. `site.json` now has `name_status: confirmed` (name
  only, logged as `user-approval`). The architecture file's identity was updated to match.

## What would make these measurable

- A slow, close orbit video or photos of the sales model around W04, W05 and the Pixel plaza, taken at a known distance or
  with the table edge in frame, re-run through `reconstruct`.
- Or the developer's elevations, sections or a plot plan (IMKAN, MVRDV), which would give `confirmed` dimensions.
- Or approval of a different presentation: the shapes as **conceptual** objects in the separate architecture layer,
  labelled render-derived and never part of `buildings/` or `site.glb`. This needs its own approval and is not built.
