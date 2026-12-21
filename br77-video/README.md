# Beach Resort Residence 77 — Arabic reel (9:16, 37.5 s)

Code for a 1080×1920, 30 fps Arabic motion-graphics reel (window → view → tower → beach/mangroves → map view-cone → stats → amenities → home view → end card).
Images, logos, map screenshots, fonts and the rendered MP4 are kept local and are not committed (see `.gitignore`).

## Rebuild
Put the brochure images and logos in `assets/` and Amiri + Noto Kufi Arabic fonts in `fonts/` (names as referenced in `index.html`), then:
```bash
python3 tools/clean_maps.py tools/src_map_wide.jpg tools/src_map_close.jpg assets   # needs opencv-python-headless
python3 audio/music.py        # original synthesized score -> audio/music.wav
node render.js                # frames -> out/frames.mp4  (node render.js --stills 5,10 for test frames)
ffmpeg -y -i out/frames.mp4 -i audio/music.wav -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 256k -shortest -movflags +faststart BR77_Arabic_Reel_1080x1920.mp4
```
Text and timings live in `index.html` (open it in a browser for a live looping preview).
