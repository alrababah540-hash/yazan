# Cover series: one word set behind the scene

Two 7-slide carousels and two 16-second Reels for Marsa Al Saadiyat and Fahid Island.

- `cutout.py`: replaces each render's sky with transparency (put originals in `cover/src/`, needs OpenCV)
- `scenes.js`: words, copy, colours and layer positions for every slide
- `node cover/render.js`: stills, 1080x1350 PNG and 2160x2700 JPG
- `node cover/render_reel.js marsa|fahid`: Reel, 1080x1920, 30 fps, silent

Only skies were replaced and overhanging leaves trimmed from the "Wake" picture; no building was altered or generated.
`kite.png` and `rock.png` in `cut/` are hand-masked from the Fahid beach and park renders; `photos/pool.jpg` is a crop of the Fahid villa pool.
Facts: Aldar releases (22 July 2026, 17 September 2026, 2 June 2025) and the Talay brochure.
Photos, cut-outs and finished files are not committed: this repo is public and the renders belong to Aldar and DCT Abu Dhabi.
