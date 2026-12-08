# Phase 5: architectural development plan

## 0. Applied after approval (2026-12-08)

| Decision | What was done | How |
|---|---|---|
| W04 is Sunstone | `name_status` → `confirmed` (name only; all W04 geometry stays `estimated`) | `save_building`, logged ("user-approval") |
| p7 candidate ids are right | used to assign render-based skins to W01–W05, S02, S03, S05 | `architecture/*.json` |
| two `measured` facts downgraded | `boundary` and `water:SEA.outline` → `estimated` (values untouched) | `studio geometry makers-district status …`, logged |
| register external references | 19 files in `sources/references/` (R4 of the collection) | `Sources.ingest`, verified |
| build the facade-detail layer (classes 1 and 2) | 26 skins on 16 buildings: Pixel grid + plaza tiles (from as-built photos, `estimated`); Waterfront and Southern Point bands/grids (renders and sales model, colours `conceptual`, pitches `estimated`) | `models/reconstruction/gen_architecture_pass1.py` → `architecture/*.json`; viewer *Reference detail*; review section I; `export/site_detail.glb` |
| W05 is The Artery | `name_status` → `confirmed` (name only) | `save_building`, logged ("user-approval") |
| massing refinements (W04, Pixel, W05) | **checked, not applied**: none measurable above the SfM noise (≈ 3–4 u); see `phase5_massing_review.md` | — |

**Storey pitch cross-check.** Bands counted on brochure p7, and windows counted on the Pixel photo, give 4.0–4.7 u per storey
on every tower (Pixel P02 4.0, W01–W03 4.0–4.3, W04 4.4, S02 4.3, S03 4.5, W05 4.7 with a weak rhythm). Sunstone
comes out at ≈ 32 storeys, against "30" in one listing. If the published 92 m is P02, then 1 u ≈ 0.88 m and a storey is ≈ 3.5–4.1 m,
which is plausible. Calibration stays unset.

**Not applied:** the massing changes above (evidence too weak), podium skins for S01/S04, and L01/L02 (no reference). Class 3 (AI) is not started.

---


*Sections 1–8 below are the original proposal (2026-12-08), kept as written. Section 0 records what was approved and
applied. The massing in `buildings/*.json` and `site.glb` is unchanged from checkpoint `pass3-baseline`; all 20 buildings
stay `estimated`. No Higgsfield credits were used and no cinematic work was started.*

References are listed in [`phase5_reference_collection.md`](phase5_reference_collection.md) (ids R1.x and R2.x).

## 1. Three classes for every visual element

| Class | Meaning | Fact status it may carry | Where it lives |
|---|---|---|---|
| **Supported by project references** | the element is visible in a project reference (sales model, developer render, architect photo), and two independent references agree, or one level-A photo of the built building shows it | `conceptual` for developer renders and the sales model, which disclaim themselves as conceptual. Pixel elements seen in as-built photos (R2.2–R2.4, once opened) can be `estimated`. None becomes `confirmed` without a drawing | separate **architecture layer** objects that cite the source page or photo |
| **Estimated from available references** | the element exists in the references, but its count, spacing or exact form has to be judged (for example, a floor-band pitch counted on a render) | `estimated` (count or spacing) on top of a `conceptual` element | same layer, with the estimate and its method recorded |
| **Conceptual AI-generated enhancement** | anything no reference shows: generated textures, invented detail, people, cars, AI-upscaled imagery, Higgsfield footage | `conceptual`, labelled "AI-generated", never in the verified model | only in separate presentation outputs, behind a "conceptual" label; never merged into `buildings/` or `site.json` |

Rules kept: no invented facades, balconies or rhythm on the verified geometry. The massing in `buildings/*.json` stays
the authority for position and shape. Architectural detail would be a *dressing* that follows the massing. It would
never move it.

## 2. Proposed technical design (generic, not Makers District specific)

- New per-project folder `architecture/<building>.json` holding *skins*. A skin has an element type (`floor_bands`,
  `vertical_fins`, `grid`, `glazing_colour`, `podium_screen`, `crown_sign`, …), parameters, a class, a fact status
  and sources. It references the building's masses by index and has no geometry of its own.
- The builder and viewer would add these as **separate objects** (`ARCH_<id>_<element>`) on their own layer, with a
  display toggle `massing | massing + reference detail`. The GLB keeps the plain massing as today. The detail goes to a
  second export, so the verified model stays clean.
- `studio check` would refuse a skin with `confirmed` status or without a manifest source, and flag a skin whose
  class is "AI-generated" if it appears in the verified export.
- The review stage would gain a section showing each skin beside the reference it cites.

This is a proposal. It is not built yet.

## 3. Waterfront group (W01–W05, low-rise L01, L02)

Candidate identities come from the order along the water in brochure p7 (R1.2), which matches the model's order from
the southern point westwards: W05, W04, W03, W02, W01. They are **candidates only**.

| Element | W01–W03 (three towers on a shared podium) | W04 (Sunstone candidate) | W05 | L01, L02 |
|---|---|---|---|---|
| Overall form | massing done (pass 1–2) | massing done; the **twin slabs joined at the top** are not modelled yet. **Supported** (R1.1, R1.2, R1.11) | massing done; shifted stacked blocks **not reliably measurable** (pass 3) | massing done |
| Facade character | **Supported**: rectangular grid with vertical fins (R1.10); dark-glass appearance in renders (R1.2, R1.7). The two references differ in tone (white model, dark render), so colour is **estimated** | **Supported**: continuous curved white balcony bands with a wave rhythm, dark glazing, a bronze core strip (R1.1, R1.5, R1.8) | **Supported**: horizontal bands with lit setback amenity floors (R1.2, R1.11) | no reference shows them clearly: plain |
| Band / floor pitch | **Estimated** (count floors on R1.2, cross-check on R1.10) | **Estimated** (count bands on R1.1, R1.2) | **Estimated** (R1.2) | none |
| Podium | **Supported**: a long podium with horizontal stripes (R1.2, R1.10). Its height is already estimated in the massing | **Supported**: bronze podium with an IMKAN sign, white fin screen, glazed retail (R1.1, R1.5). The exact screen shape is **estimated** | **Estimated** from R1.2 | none |
| Crown / signage | **Supported**: IMKAN crown on one tower (R1.2, R1.7) | top bridge (R1.1) | none | none |
| Name / identity | **unknown**; possibly Dewan's V02/V03 "The Loop" (R2.9), **unproven** | **Sunstone, needs your confirmation** | unknown | unknown |
| Materials, real colours | AI only (no spec) | brochure renders only, so **conceptual**; p54 material list unusable (R1.9) | AI only | AI only |

**Reliable improvements:** W04 twin slabs joined at the top (a massing change, through the logged geometry editor,
from R1.1 + R1.11, after your Sunstone confirmation). Band/fin skins for W01–W05 as `conceptual` objects with
estimated pitch.

**Not reliable:** W05 block offsets, true colours and materials, anything on the land side of W01–W03 (no reference
shows it).

## 4. Pixel group (P01–P07)

Pixel is **the only built building group** and has an architect (MVRDV) with published completion photos (R2.1–R2.5).
It is the one place where real appearance can be supported above render level.

| Element | Class | Evidence |
|---|---|---|
| 7 towers around a central plaza | **Supported**: count and layout match the model already | R2.1, R1.12, SfM |
| Outer facades: concrete panels with an oyster-shell relief, light grey | **Supported** (architect text), to be verified on the as-built photos | R2.1–R2.4 |
| Plaza-facing facades: shading screens in pastel ceramic tiles (14 colours reported) | **Supported** for the existence of the screens and the pastel palette. The tile pattern per tower is **estimated** until the photos are traced; the exact colours are estimated | R2.2, R2.4 |
| "Pixelated" stepped lower blocks / terraces towards the plaza | **Supported** (all references and the model show it). Step sizes **estimated**; their massing is not modelled yet | R2.1, R1.12 |
| Window grid (white frames on grey) | **Supported** on the sales model (R1.12); rhythm **estimated** | R1.12 |
| Heights | tallest tower reported **92 m** (R2.2). This is a published figure, not a drawing. See section 6 | R2.2 |
| Plaza landscape (BIG) | **Supported** that it exists; layout **estimated** from photos | R2.7, R1.12 |
| Interiors | none (no floor plans) | none |

**Reliable improvements:** stepped base blocks (massing, from the model photos, cross-checked with as-built photos),
the outer/inner facade split (grey concrete outside, pastel screens inside), the window grid as a texture skin. This is
the group where "photoreal" can honestly mean *close to the real building*, once the as-built photos are opened and
recorded as sources.

## 5. Southern Point group (S01–S06)

No official or press reference was found for these towers. The brochure renders (R1.2, R1.7) and the sales model
(R1.13) are the only references. Everything here stays at render level (`conceptual` skins).

| Element | S02, S03 (twisted towers) | S05 (stacked blocks) | S06 (S-wave slab) | S01, S04 (podiums) |
|---|---|---|---|---|
| Overall form | massing done; twist amount **estimated** (pass 3) | massing done; small lateral offsets not modelled | massing done; waist and rising roof end not measurable | massing estimated |
| Facade character | **Supported**: continuous thin horizontal balcony fins/bands that follow the twist, dark glazing between (R1.2, R1.7, R1.13) | **Supported**: horizontal bands per block (R1.2, R1.13) | **Supported**: horizontal bands (R1.13) | **Supported**: lit retail level, green roof terraces (R1.13) |
| Band pitch, fin depth | **Estimated** (count on R1.2 and photos 2007–2010) | **Estimated** | **Estimated** | **Estimated** |
| Lean / twist detail visible in renders | R1.2 shows a strong lean on the tallest tower. It could help narrow the S02/S03 twist range, but it is a render, so any change would stay `estimated` and would need your approval | none | none | none |
| Names | unknown | unknown | unknown | unknown |
| Materials, colours | AI only | AI only | AI only | AI only |

**Reliable improvements:** horizontal band skins following the existing twisted, stacked and curved massing, as
`conceptual` objects. Nothing for exact geometry without a slow orbit video or elevations (see `accuracy_notes.md`).

## 6. Scale cross-check from Pixel (proposal, not applied)

If the 92 m figure (R2.2) is the tallest Pixel tower and that tower is P02 (104 u, the tallest Pixel mass), the
implied scale is **about 0.88 m per model unit** (table long side about 885 m). This would give S02 about 199 m,
W01 about 151 m and W04 about 125 m. Two cautions:
- sales models are not always built to a uniform vertical scale, and
- 92 m comes from press, not from a drawing.

I suggest using it only as a **plausibility check** against the scale you supply (model scale + table length). The
calibration stays unset until you set it.

## 7. Proposed workflow (stages and approval gates)

1. **References (this step).** You review the collection and say which references may be used, and whether W04 is
   Sunstone.
2. **Open and register the external references.** Needs network access to the listed hosts, or you supply the
   images. Each one gets a manifest entry with its licence note; the files go under `sources/references/`. Nothing is
   copied without your approval.
3. **Reference-detail skins (classes 1 and 2 only).** Build the architecture layer described in section 2: bands,
   fins, grids, podium screens and crowns, each citing its source. Add a review section comparing each skin with its
   reference. Stop for review.
4. **Massing refinements supported by references** (W04 twin slabs, Pixel stepped bases): through the logged
   geometry editor, one change per building, each with before/after review images. Stop for review.
5. **Photorealistic look-dev** (lighting, PBR materials with neutral colours where no reference exists). This is
   labelled "reference-detail render, not photographic" until the materials are confirmed.
6. **Class 3 (AI enhancement), only with your explicit approval:** separate outputs labelled conceptual and
   AI-generated. Higgsfield only after your separate approval and a cost estimate.

## 8. What cannot be done honestly with the current references

- True facade materials and colours for anything except Pixel.
- Exact band counts, floor counts or floor heights (all are counted on renders, so they are estimates).
- Balcony shapes beyond the general curve visible on Sunstone.
- Building names other than Pixel, and Sunstone (unconfirmed).
- Interiors of any kind.
