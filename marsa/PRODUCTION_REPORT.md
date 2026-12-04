# MARSA VIEWS — FOUR YEARS LATER · Production verification report

**Deliverable:** `output/MARSA-VIEWS-FOUR-YEARS-LATER.mp4`
Extras: `output/MARSA-VIEWS-FOUR-YEARS-LATER.ar.srt` (Arabic subtitles), `output/MARSA-VIEWS-cover.jpg` (reel cover), `output/instagram_caption_ar.txt`.

## Technical verification (ffprobe / ffmpeg, final file)
| Check | Result |
|---|---|
| Duration | 35.000 s (1050 frames) |
| Video | H.264 High @ L4.2, 1080×1920 (9:16), 30 fps, yuv420p, Rec.709 tagged, ~14 Mbps |
| Audio | AAC-LC, 48 kHz stereo, 320 kbps |
| Loudness | −14.2 LUFS integrated, −1.4 dBFS sample peak (two-pass loudnorm, TP target −1.5) |
| Speech vs music | Voice 8–11 dB above the ducked music in every spoken section |
| Full decode | Passed, no errors |
| Container | MP4, faststart (moov first), no watermark, no brokerage branding |
| Subtitles | Burned in (Arabic, rendered by Chromium for correct shaping/RTL) + separate SRT |

## Tools actually used
| Stage | Tool |
|---|---|
| Source analysis, tracking | FFmpeg, OpenCV (Lucas–Kanade optical flow for the waterfront pin) |
| Compositing / grading | Python + NumPy/OpenCV (`render.py`, deterministic, frame = f(time)) |
| Typography, phone UI | Headless Chromium (Playwright), IBM Plex Sans Arabic + Cormorant Garamond (OFL) |
| Arabic voice | Piper `ar_JO-kareem-medium` (Jordanian Arabic, offline TTS, MIT-licensed model) |
| Music & SFX | Original synthesis in NumPy/SciPy (`audio/score.py`); no third-party music |
| Encode | FFmpeg / x264 / AAC |
| Higgsfield AI | Connected and inspected: balance **10 credits**; the cheapest pilot clip costs 15 credits and a 5 s 1080p clip 80. **0 credits consumed** and nothing was generated |

## Sources and how each was used
- `src/vidA.mp4`, `src/vidB.mp4`: owner-supplied phone videos of the physical scale model of the community. VidA, 20.7–25.2 s: district overview (towers, road loop, parks). VidA, 6.3–8.2 s, slowed to 0.68×: waterfront orbit around the twisted towers. The architecture is shown exactly as filmed: no generative re-rendering, so there is no geometry drift. VidB was not used because it shows a third-party office sign.
- Six owner-supplied official IMKAN renders, cropped to the image area only. Removed: website menus, the "Page 10 of 59" brochure footer, and a third-party billboard/phone-brand area. A 1–4 px screenshot seam in two renders was repaired.

## Claim register
| On-screen / spoken claim | Source | Status |
|---|---|---|
| Marsa Views by IMKAN · Makers District · Al Reem Island, Abu Dhabi | Client confirmed project = Marsa Views by IMKAN, jurisdiction Abu Dhabi; official brochure page; Property Finder listing | Verified |
| Waterfront promenade 1 km, climate-controlled | Brochure p.10: "Stretching 1 kilometer along the breathtaking waterfront… city's first climate-controlled promenade" | Verified (community feature) |
| Prices from AED 1.75 million | Provided by the client in chat (not checked against an official price list) | **Client-supplied: confirm before publishing** |
| "Easy" / flexible payment plan | Provided by the client; no percentages shown | Client-supplied, kept non-specific |
| "Four years later" | Fictional storytelling device; no completion date is claimed | Disclosed as fiction |
| Handover date, unit types, sea views, ROI | Not stated anywhere | Omitted |

## Disclosures in the video
- 0–4.4 s: «تصوّر مستقبلي تخيّلي» (imagined future visualization)
- 4.6–9.4 s: «محادثة تمثيلية» (reenacted conversation), also shown in the chat header
- 16.9–21 s and 29.6–35 s: «تصوّر مستقبلي لأغراض توضيحية» (future visualization for illustration)
- 21.6–28.8 s: «صور توضيحية · الأسعار قابلة للتغيير» (illustrative images · prices subject to change)
- No investment, return or completion guarantees. No phone numbers or timestamps in the chat. No fake testimonials.

## Deviations from the brief and remaining limitations
1. **No on-camera actor, lip-sync or generated "photorealistic transformation."** With 10 Higgsfield credits not even one pilot was possible, and I did not buy credits. The narrative scenes are first-person instead: the viewer *is* the buyer. The voice carries the emotion, and a deterministic phone composite stands in for the over-the-shoulder shot. The "masterplan → reality" step is a light-sweep match cut from the real scale model (twisted towers) to IMKAN's official render showing the same twisted towers. That is the more accurate choice architecturally, but it is not a generative transformation.
2. **Exact Marsa Views tower not marked.** None of the materials identify which building on the model is Marsa Views, so the pin marks the verified waterfront and the labels mark the district. Tell me which tower it is and I'll add a tracked pin.
3. **The renders show the wider Makers District,** including imagery from IMKAN's Sunstone page, not confirmed Marsa Views-specific architecture. They are labelled as illustrative.
4. **Low-resolution source footage.** The model footage is 832×464, upscaled about 2.2× with Lanczos and sharpening. It is not native 1080p detail.
5. **Synthetic voice.** The Arabic voice is offline TTS (Jordanian), not a voice actor. It is intelligible, but less natural than a human read. To swap one in, replace `audio/vo/m*_t.wav` and re-run `audio/score.py` + `build.sh`.
6. **Publication blocker (Abu Dhabi, confirmed jurisdiction).** Since 7 July 2025 every Abu Dhabi property ad needs an ADREC **Madhmoun** advertising permit, applied for through DARI before publishing. None were provided and none were invented, so the reel is **not cleared for publication** until those are added. Negative space is left below the call to action for them and for contact details.

## Internal QA score (self-assessed, not certification)
Architecture/geography 22/25 · Photorealism/temporal consistency 15/20 · Storytelling 12/15 · Editing 9/10 · Factual accuracy 9/10 · Arabic/audio 7/10 · Graphics/typography 5/5 · Commercial 4/5 → **83/100**. The 95 target was not reached. The main gaps are the missing live actor and lip-sync, the synthetic voice and the low-resolution source footage, all of which need paid generation, a voice actor or better footage.

## Rebuild
`python3 audio/tts.py` → `python3 audio/score.py` → `node build/cards.js` (Playwright) → `python3 render.py` → `bash build.sh`
