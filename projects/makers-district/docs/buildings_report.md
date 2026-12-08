# Buildings report: Makers District

Units: **model units (u), UNCALIBRATED: relative sizes and positions only, no real-world metres**.

Status per building is the weakest status of the facts it is built from. `confirmed` needs an official
drawing or developer figure; with only model footage the best possible status is `measured` (and, before
calibration, only in relative model units).

| id | name (status) | what it is | group | overall | footprint | height | twist | completeness | top (u) | top (m) | frames | simplifications / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W01 | — (unnamed: no source names it) | blue-lit tower on a podium | Waterfront | **estimated** | estimated | estimated | — | partial | 171 | uncalibrated | 51 |  |
| W02 | — (unnamed: no source names it) | white grid-facade tower on a podium | Waterfront | **estimated** | estimated | estimated | — | partial | 168 | uncalibrated | 59 |  |
| W03 | — (unnamed: no source names it) | white grid-facade tower on a podium (roof pool seen in frames) | Waterfront | **estimated** | estimated | estimated | — | partial | 167 | uncalibrated | 69 |  |
| W04 | Sunstone (estimated) | stepped slab building: lower slab + taller slab | Waterfront | **estimated** | estimated | estimated | — | partial | 141 | uncalibrated | 78 | above z≈80 only the water-side slab remains (twin slabs joined at the top in photo 2000 are drawn as one plain slab) |
| W05 | — (unnamed: no source names it) | purple-lit tower of shifted stacked blocks (drawn as one mass) | Waterfront | **estimated** | estimated | estimated | — | partial | 142 | uncalibrated | 89 | SfM points, per-height-band extents. The shifted stacked blocks seen in photo 2001 and in registered frames 052 and 064 are not modelled: their offsets are only 2-4 px in the registered frames, the lower floors are hidden and the SfM height bands shift by at most about 3 u (noise level), so they cannot be reconstructed reliably from this footage (pass 3 review) |
| P01 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 88 | uncalibrated | 83 |  |
| P02 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 104 | uncalibrated | 82 |  |
| P03 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 78 | uncalibrated | 85 |  |
| P04 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 97 | uncalibrated | 87 |  |
| P05 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 74 | uncalibrated | 90 |  |
| P06 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 90 | uncalibrated | 91 |  |
| P07 | — (unnamed: no source names it) | grid-facade tower of the Pixel cluster (zone name per brochure p9; building names unknown) | Pixel | **estimated** | estimated | estimated | — | partial | 65 | uncalibrated | 95 |  |
| S01 | — (unnamed: no source names it) | shared podium of the twin twisted towers | Southern point | **estimated** | estimated | estimated | — | partial | 36 | uncalibrated | 97 |  |
| S02 | — (unnamed: no source names it) | twisted triangular tower | Southern point | **estimated** | estimated | estimated | estimated | partial | 225 | uncalibrated | 88 | triangular plan (rounded corners not modelled): roof corners picked in frame 070_f_00077 and back-projected at z=225, then size/rotation/offset fitted to silhouette marks in 4 frames (070, 012, 103, 120 |
| S03 | — (unnamed: no source names it) | twisted triangular tower | Southern point | **estimated** | estimated | estimated | estimated | partial | 168 | uncalibrated | 97 | triangular plan (rounded corners not modelled): roof corners picked in frame 063_f_00069 and back-projected at z=168 |
| S04 | — (unnamed: no source names it) | podium of the stacked and wavy towers | Southern point | **estimated** | estimated | estimated | — | partial | 30 | uncalibrated | 119 |  |
| S05 | — (unnamed: no source names it) | stacked tower on a rounded-triangle plan: 4 blocks separated by 3 recessed bands | Southern point | **estimated** | estimated | estimated | — | partial | 182 | uncalibrated | 121 | rounded-triangle plan (sides 111/94/92 u, corner radius 7): fitted to silhouette marks in 6 frames, 3 px RMS (pass 3). Small lateral offsets between the blocks are visible but not modelled |
| S06 | — (unnamed: no source names it) | wavy-facade tower: S-curved slab | Southern point | **estimated** | estimated | estimated | — | partial | 138 | uncalibrated | 120 | 3.2 px RMS, was 11 px). The waisted elevation was tested (stacked masses scaled 0.9-1.2) and is not measurable at this resolution, and the rising curved end of the roof is not modelled |
| L01 | — (unnamed: no source names it) | long low beach building on the east beach | Waterfront low-rise | **estimated** | estimated | estimated | — | partial | 10 | uncalibrated | 65 | terraces and canopies not modelled |
| L02 | — (unnamed: no source names it) | low beach-club building with a pool deck (south-east beach) | Waterfront low-rise | **estimated** | estimated | estimated | — | partial | 7 | uncalibrated | 120 | the pool on its deck is not modelled |

## Summary

- **estimated**: 20 (W01, W02, W03, W04, W05, P01, P02, P03, P04, P05, P06, P07, S01, S02, S03, S04, S05, S06, L01, L02)
- **incomplete or partial**: 20 (W01, W02, W03, W04, W05, P01, P02, P03, P04, P05, P06, P07, S01, S02, S03, S04, S05, S06, L01, L02)

Comparison images: `renders/compare/<id>.jpg` (the building highlighted in yellow over the frames that see it best)
and `renders/compare/overview_*.jpg` (footage | model overlay).
