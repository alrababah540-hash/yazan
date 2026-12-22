# Connected: connectivity carousel for Marsa Al Saadiyat and Fahid Island

`node connect/render.js` writes 8 slides at 1080x1350 (PNG) and 2160x2700 (JPG) to `connect/out/`.
Palette: sand #E6D5B8, slate #4B5563, dark #1F2937. One route line runs unbroken through all 8 slides.

Sources
- Rail, roads, tunnels, bridge, 46 km loop, 140 km paths, 150 m: Aldar release on Marsa Al Saadiyat, 22 July 2026
- Distances from Talay (100 m to 1.5 km): Talay brochure, marked approximate
- Fahid drive times: Aldar project pages for Beach House, Beach Residences and Beach Terraces
- Fahid walking and cycling: Aldar's Fahid Island launch release; E12: Aldar's acquisition release
- Map: `data/abudhabi_map_v2.json` (Overture Maps / OpenStreetMap, ODbL); the route on it is schematic

Photos and finished slides are not committed: this repo is public and the renders belong to Aldar.

## Separate decks (latest)
`node connect/render_decks.js` renders `decks.html`: 7 slides for Marsa (`marsa-1..7`) and 7 for Fahid (`fahid-1..7`). `connect.html` is the earlier combined version.
Fahid's coastline, beach and home figures: Aldar's Fahid Island launch release. Yas and Saadiyat attractions on `fahid-3` are general knowledge, not from Aldar's drive-time pages.
