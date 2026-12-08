# Accuracy summary (review after pass 3)

Every element below stays `estimated` or partial. "Supported by footage" means the shape was checked against
registered footage frames. It does not mean confirmed: there is no official drawing and no scale yet.

## Geometry supported by footage (checked against registered frames)

- **Building positions and plan layout** of all 18 towers/podiums: traced from the reconstructed point cloud
  and overlaid on 122 registered frames (`renders/compare/`).
- **Tower heights relative to each other**: the 97th-percentile point height inside every footprint is within
  about 4 u of the modelled top.
- **S02, S03 plans**: triangular roofs back-projected from roof corners seen in frames 070 and 063.
- **S05 plan**: rounded triangle fitted to outlines in 6 frames (about 3 px RMS). Its block and recess heights come from photo 2009.
- **S06 plan**: S-wave slab fitted to outlines in 4 frames (3.2 px RMS).
- **Base-plane context** read from the footage orthophoto: pools, canal loop, lawns, west roads,
  ring pier, breakwaters and pontoons (outline tolerance 2–5 u).

## Geometry that remains estimated (visual judgement or weak evidence)

- **Twist angles**: S02 −35° (plausible −30…−45) and S03 +90° (+75…+110). Outlines cannot fix the twist
  amount, so these come from shaded test renders.
- **Low-rise heights**: L01 10 u, L02 7 u (few points, ±3 u).
- **Podium heights and extents** (S01, S04, waterfront podiums).
- **Road widths**, and the R2 route where towers cover it in the mosaic.
- **Sunstone identification of W04**: confirmed by the user 2026-12-08 (name only; the geometry stays estimated).

## Elements that are incomplete or not modelled

- **W05** shifted stacked blocks (one plain mass). The offsets are 2–4 px and the lower floors are hidden.
- **S05** small lateral offsets between blocks. **S06** waist, which was tested and could not be measured, and the rising curved end of its roof.
- **S02/S03** rounded corners.
- **W04**: the twin slabs that join at the top (checked in Phase 5: the SfM step is 4.5 u, at noise level; `phase5_massing_review.md`).
- **Pixel towers**: stepped blocks.
- **Facades, balconies and rooftop details** of all buildings: plain massing only, by rule.
- **Roads** in the middle and south of the site (the mosaic is too ghosted there), the road ring around the canal,
  the Pixel-cluster low buildings, podium and deck pools, individual trees, beach furniture, and breakwater crest heights.
- **Interiors**: none. No reliable floor plans were supplied.

## Areas that need better reference footage

- A **slow, low orbit around the southern point** (S01–S06), or elevations, to fix the twists, the S06 waist and roof, and the S05 offsets.
- **Close photos around W05** from two or more sides, to place its shifted blocks.
- **Vertical (top-down) photos** of the middle and south of the table, for the road network and the Pixel low buildings.
- **Side views of the east beach**: L01/L02 heights, breakwater crests, the pier deck.
- **Any masterplan or site plan**, which would replace most orthophoto tracing.

## Measurements that require scale calibration

All lengths, heights, widths, areas and road widths are in model units (1000 u = the table's long side). To give
metres, set the model scale (e.g. 1:500) and one measured model length (the table length in cm) in the dashboard
(Scale and geometry). Twist angles, rotations and height ratios are scale-free and stay as they are.
