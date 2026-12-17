# Seed Residences — Brochure Film (Reel 2)

Second Instagram Reel for **Yazan Aljalamneh** (050 500 4472), built **only** from the official
*MODON Seed Residences* brochure (39 pages): its renders and its published facts.
Reel 1 (`../reel_seed/`) used the Modon interactive platform; this one is more detailed and investor-focused:
numbers, amenities, unit sizes and travel times.

| Spec | Value |
|---|---|
| Format | 1080 × 1920, 9:16, H.264 + AAC, 30 fps |
| Duration | 35.0 s |
| Look | Dark luxury: gold (#C9A96E), ivory and taupe on graded official renders |
| Audio | English VO (Kokoro, British male) + original synthesised score, mastered to −14 LUFS |

## Facts used (all from the brochure)

| On screen / VO | Brochure source |
|---|---|
| "What Next Looks Like" | p2 headline |
| Seed Residences by Modon, AlMarkaz ADGM | cover, p15 |
| Rising 40 storeys alongside L'IMAD Towers | p15 |
| One Island. Three Districts. | p3 |
| Connected by Nature. Surrounded by Water. | p3 |
| 1.3M sqm total site area · 14,000+ homes · 6 km waterfront · 70-berth marina | p9, "AlMarkaz ADGM at a Glance" |
| Sky Deck, Swimming Pool, Private Cinema, Sky Lounge | p16–p24 |
| Padel court, fitness studio, creative studio, entertainment lounge, retail & dining, multipurpose spaces, outdoor lounge (ticker) | p16 amenity icons, p19, p23, p25–p27 |
| Front Views for All Residences | p29 |
| Refined Interiors. Effortless Living. | p28 |
| 1 BR 77–84 sqm · 2 BR 117–141 sqm · 3 BR 161–220 sqm (total GSA) | p35–p37 |
| Galleria 3 min · Louvre Abu Dhabi 5 min · Disneyland Abu Dhabi 20 min · Zayed Intl Airport 25 min · DIFC 30 min | p4 map |
| "Where Ambition Inspires Living." | p15, p39 |

Nothing was invented: no prices, payment plans, handover dates, ROI or yields. Footnotes on screen give the
source for the figures, unit sizes ("subject to change") and travel times ("indicative").

## Scene breakdown

| # | Time | Visual (brochure page) | Motion | Text / graphics | VO |
|---|---|---|---|---|---|
| 1 Hook | 0.0–4.0 | L'IMAD twin towers at blue hour (p38) | Higgsfield crane, fade from black | ALMARKAZ ADGM · ABU DHABI / *What next looks like.* | "This is what next looks like." |
| 2 Reveal | 4.0–9.0 | Seed Residences towers (p15) | Higgsfield push-in, gold flare + impact | SEED / RESIDENCES / BY MODON · ALMARKAZ ADGM / *Rising 40 storeys alongside L'IMAD Towers* | "Seed Residences, by Modon. Rising forty storeys." |
| 3a Island | 9.0–12.3 | Island aerial (p9) | Higgsfield aerial glide | ONE ISLAND / One island. *Three districts.* | "One island. Three districts." |
| 3b At a glance | 12.3–16.0 | Island masterplan (p6) | Higgsfield top-down descent, darkened | Counters 1.3M SQM · 14,000+ HOMES · 6 KM WATERFRONT · 70 BERTH MARINA | "1.3 million square metres, framed by six kilometres of waterfront." |
| 4 Amenities | 16.0–23.4 | Sky Deck (p17) → Pool (p20) → Cinema (p24) → Sky Lounge (p18) | 4 Higgsfield clips; amenity ticker | Captions + scrolling list | "A sky deck. A swimming pool. A private cinema. A sky lounge." |
| 5 Residences | 23.4–28.6 | Balcony view (p29) → living room (p30) | Higgsfield dolly → Higgsfield push-in | *Front views for all residences* → table of unit sizes | "Front views, for all residences." / "One, two and three-bedroom homes." |
| 6 Location | 28.6–31.6 | District view with L'IMAD (p3) | Higgsfield drone rise, darkened | Timeline 3 / 5 / 20 / 25 / 30 MIN | "Five minutes to the Louvre. Thirty to DIFC." |
| 7 Close | 31.6–35.0 | Seed Residences crown (p1) → blurred end card | Higgsfield orbit, impact | SEED RESIDENCES / *Where Ambition Inspires Living.* → Yazan Aljalamneh end card, 050 500 4472 | "Where ambition inspires living." |

## Voiceover script (English)

```
[0.35]  This is what next looks like.
[4.25]  Seed Residences, by Modon. Rising forty storeys.
[9.35]  One island. Three districts.
[11.85] 1.3 million square metres, framed by six kilometres of waterfront.
[16.45] A sky deck. A swimming pool. A private cinema. A sky lounge.
[23.60] Front views, for all residences.
[25.90] One, two and three-bedroom homes.
[28.70] Five minutes to the Louvre. Thirty to DIFC.
[32.30] Where ambition inspires living.
```

## Images per scene (all from the brochure; extracted to `modon_seed_residences/brochure/raw/`)

| Scene | File | Brochure page | Use |
|---|---|---|---|
| 1 | img-038-071.jpg | p38 night towers | Higgsfield clip hf1 |
| 2 | img-015-044.jpg | p15 Seed Residences | Higgsfield clip hf2; cover |
| 3a | img-009-038.jpg | p9 aerial | Higgsfield clip hf3 |
| 3b | img-006-027.jpg | p6 island masterplan | Higgsfield clip hf9 |
| 4 | img-017-046.jpg | p17 Sky Deck | Higgsfield clip hf4 |
| 4 | img-020-049.jpg | p20 Swimming Pool | Higgsfield clip hf5 |
| 4 | img-024-053.jpg | p24 Cinema | Higgsfield clip hf10 |
| 4 | img-018-047.jpg | p18 Sky Lounge | Higgsfield clip hf6 |
| 5 | img-029-058.jpg | p29 Front Views | Higgsfield clip hf7 |
| 5 | img-030-059.jpg | p30 Living Room | Higgsfield clip hf11 |
| 6 | img-003-002.jpg | p3 One Island | Higgsfield clip hf12 |
| 7 | img-001-000.jpg | p1 cover tower | Higgsfield clip hf8 |

The 9:16 crops sent to Higgsfield are in `hf_inputs/`. Model: Seedance 2.5 (Higgsfield `auto`), image-to-video,
5 s, 1080p, no generated audio. All 12 shots are Higgsfield motion clips (no static slides); only the stable part of each clip is used.
Not used: p14 (Equinox Hotel, a third-party brand), p2 (the skyline has the AlMarkaz logo built into the image),
and p22 (the car branding is prominent).

## Caption (suggested)

> **What next looks like.** ✨
> Seed Residences by Modon: 40 storeys rising alongside L'IMAD Towers in AlMarkaz ADGM, Abu Dhabi.
>
> 🏝 One island, three districts, with 6 km of waterfront
> 🏊 Sky deck, pool, private cinema, sky lounge and padel court
> 🌅 Front views for all residences
> 🛏 1, 2 & 3-bedroom homes (77–220 sqm)
> 🚆 5 min to the Louvre Abu Dhabi, 30 min to DIFC
>
> For floor plans, availability and the official brochure, call or WhatsApp **Yazan Aljalamneh: 050 500 4472**
>
> #SeedResidences #Modon #AlMarkazADGM #AbuDhabiRealEstate #OffPlan #AbuDhabi #LuxuryLiving #InvestInAbuDhabi #UAEProperty

## Rebuild

```bash
cd reel_seed_brochure
../tools/venv/bin/python audio/tts.py          # VO
../tools/venv/bin/python audio/score.py        # music + mix -> build/mix.wav
rm -f build/seg_*.mp4
for r in "0 270" "270 540" "540 800" "800 1050"; do set -- $r; ../tools/venv/bin/python compose.py --from $1 --to $2 & done; wait
./build.sh                                     # concat, loudness master, mux, SRT
../tools/venv/bin/python cover.py
```
