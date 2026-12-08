# Proposed cinematic workflow (Higgsfield): awaiting your approval

Status: **proposal only. No credits have been spent.** Balance at the last check: 3,010 credits.
The prices below are free quotes from `estimate_video_cost` (no job submitted), 2026-12-08.

## What it would do

Higgsfield's `seedance_2_5` video model accepts a **start image and an end image** and generates the camera move between them. We would give it two of our own verified renders (same model, two camera positions) and a prompt that asks only for camera motion and light.

| shot | start frame | end frame | length | format | quote |
|---|---|---|---|---|---|
| A. aerial push-in | `renders/model_top.png` (aerial plan) | `renders/model_persp_b.png` | 5 s | 16:9 | 35 credits |
| B. waterfront glide | `renders/model_persp_a.png` | `renders/model_persp_d.png` | 5 s | 16:9 | 35 credits |
| C. reel | `renders/model_persp_c.png` | `renders/model_low_a.png` | 10 s | 9:16 | 70 credits |

Test batch: shot A only = **35 credits**. All three = **140 credits**. Quotes were made without the image inputs attached; the price is re-quoted with the real frames before anything runs.

Prompt (all shots): *"Smooth, slow camera move between the two frames. Keep every building exactly where it is, with the same shape and height. Do not add or remove buildings. Soft daylight."*

## What you should expect (and what it is not)

- Our renders are **plain white massing**. A video model will tend to add facades, windows, materials and people. Those details are **invented by the AI**, not taken from the project.
- Every clip is therefore labelled **conceptual**:
  - it is stored in `videos/ai/<date>_<model>_<n>.mp4`;
  - a manifest entry records the prompt, the model, the input frames, the credits and the status `conceptual`;
  - an "AI-generated visualisation, not project geometry" caption is burned in.
- AI footage never goes back into `site.json`, the building specs or the GLB, and it never replaces the verified 3D model.
- **Before calibration**, our renders have no real scale. That does not stop a visual clip, but the clip says nothing about real heights.

## Alternatives that cost no credits

- **Our own fly-through:** the `cinematic` stage renders an orbit of the verified model (H.264, 1280×720, about 35 s on CPU here). It is plain massing, but it is fully faithful.
- **Atmosphere shots from the real model footage:** these would be AI-enhanced and still conceptual.

## Your decision

Reply with one of:
1. "Run test shot A" (≈35 credits).
2. "Run A–C" (≈140 credits).
3. "Wait": continue to Phase 4 first, for example better renders after calibration or refined geometry.
