# Letters built into the scene: facts carousels

Two 8-slide carousels (Marsa Al Saadiyat, Fahid Island). One number per slide becomes stone, sand, light, cloud or water inside the render; the panel below explains it.

1. `node merge/guides.js`: sets each word in Bodoni Moda at its exact place on the render (`guide/`)
2. Higgsfield image editing turns the flat word into a real object; results go in `gen/<id>.png`
3. `slides.js` holds all copy and sources; `node merge/render.js` writes 1080x1350 PNG and 2160x2700 JPG

Changes to the renders: lettering added, sky extended on the covers and last slides, and a sandbank behind "67%" replaced with open water. Buildings were compared with the originals on five pictures (Dar al Funoon, two villas, two Fahid aerials) and match.
Facts: Aldar releases (2, 9 and 20 June 2025; 22 July and 17 September 2026), Aldar project pages, DCT Abu Dhabi, and the Talay brochure (villa counts and sizes).
Left out on purpose: prices, payment terms, sales figures for Talay (not confirmed from a primary source), yields.
Renders and finished slides are not committed: this repo is public and the pictures belong to Aldar and DCT Abu Dhabi.
