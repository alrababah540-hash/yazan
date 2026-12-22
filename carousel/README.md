# Carousel: Marsa Al Saadiyat and Fahid Island

`node carousel/render.js` writes 8 slides to `carousel/slides/` (4:5, 2160x2700).
Colours come from the brand palette in `scene/brand.json`.

The photos and rendered slides are not committed: the renders belong to their owners and this repo is public.
To rebuild, put these files in `carousel/photos/`:

| File | Owner | Source page |
|---|---|---|
| marsa-promenade, marsa-waterfront, marsa-daralfunoon-night | Department of Culture and Tourism Abu Dhabi | archdaily.com/1053993 |
| talay-villa | Aldar | aldar.com, Talay launch release (17 Sep 2026) |
| fahid-residences | Aldar | aldar.com, Fahid launch-week sales release (20 Jun 2025) |
| fahid-beach, fahid-aerial, fahid-park | Aldar | domusweb.it, Kengo Kuma Fahid gallery (10 Dec 2025) |

## One carousel per project (animated)

`decks.html` holds both 7-slide decks. `node carousel/render_decks.js stills` writes the stills, and
`node carousel/render_decks.js video <marsa|fahid> <1-7>` writes a 6 s clip. Output goes to `carousel/out/` (not committed).

Extra photos: `marsa-daralfunoon` (DCT Abu Dhabi, archdaily.com/1053993); `fahid-villa`, `fahid-boardwalk` (Aldar, Domus gallery above).
