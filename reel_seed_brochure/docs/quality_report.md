# QC report: Seed Residences brochure film (Reel 2)

## Technical

| Check | Result |
|---|---|
| Resolution / aspect | 1080 × 1920, 9:16 ✔ |
| Frame rate | 30 fps constant ✔ |
| Duration | 35.000 s ✔ (target 30–35 s) |
| Video | H.264 High, yuv420p, CRF 18 / maxrate 20 Mb/s, faststart; about 72 MB (under GitHub's 100 MB limit) |
| Audio | AAC 320 kb/s, 48 kHz stereo; integrated loudness −14.0 LUFS, true peak ≤ −1 dBTP, LRA 2.9 LU ✔ (Instagram target) |
| VO overlaps | None. The 9 lines are spaced 0.2–2.3 s apart; the last line ends at 34.63 s, before the 35 s fade |
| Safe areas | Key text is between y 250 and 1830; the watermark is at the top left, clear of the IG UI on the right; the cover's key content is inside the 4:5 grid crop |
| Subtitles | `output/seed_residences_brochure_reel.srt` (VO lines) |

## Fact check (brochure only)

Every number on screen and in the VO is in the brochure:
- 40 storeys
- 1.3M sqm
- 14,000+ homes
- 6 km of waterfront
- 70-berth marina
- unit sizes of 77–84, 117–141 and 161–220 sqm
- travel times of 3, 5, 20, 25 and 30 min

No prices, payment plans, dates, ROI, yields or handover claims appear. Sizes carry "subject to change" and
travel times "indicative"; both footnotes cite Modon as the source.
One label from an early draft that was not in the brochure ("PLANNED" under 14,000+ homes) was removed.

## Image integrity

- All 12 shots start from official brochure renders. Higgsfield (Seedance 2.5) clips were reviewed frame by frame.
  Architecture, facades and tower counts stay consistent in the parts used.
- Excluded:
  - p14 Equinox Hotel (third-party brand)
  - p2 skyline (has the AlMarkaz logo built into the image)
  - the aerial crop was moved so an Equinox sign stays out of frame.
- Clip 9 starts at 0.8 s to skip a generated cloud in its first frames.

## Fixes made during QC

1. Removed the gold light flare at 23.4 s: it blew out the bright sky on the balcony shot.
2. Replaced the four 2.5D still moves (masterplan, cinema, living room, district) with Higgsfield motion clips,
   so the film has no static slides.
3. Strengthened the cover gradient for title legibility.
4. Re-encoded the delivery file from about 141 MB to about 72 MB.

## Known limitations

- The voice is synthetic (Kokoro, British male). For a final paid campaign, a human VO could be recorded to the same script and timings.
- Renders are artist's impressions; the end card and cover say so.
