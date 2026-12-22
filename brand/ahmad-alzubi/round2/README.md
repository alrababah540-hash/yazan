# Round 2: nine new directions

`svg/` holds each concept's logo and monogram on dark, on light, in black and in white. `monogram-small` is a simplified drawing for under about 48 px. `png/` holds a square profile picture for each.

Lead: **1 Arcade**. Runners-up: 5 Masthead, 7 Catwalk.

Fully custom lettering: 1, 3, 7, 8, 9. Modified from open-licence fonts (SIL OFL): 2 Inter Tight, 4 Castoro Titling, 5 League Gothic and Fraunces, 6 Cormorant Upright.

Rebuild, in `source/`, with the npm `@fontsource` packages unpacked under `$FONTS/<name>/`: `python3 export2.py <board folder> <round 1 canvas.json> jobs.json && node png.js jobs.json ..`
