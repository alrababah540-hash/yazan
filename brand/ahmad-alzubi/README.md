# Ahmad Alzu'bi identity

| Folder | Contents |
|---|---|
| `svg/` | Final logo, vector outlines (no fonts needed) |
| `png/` | Instagram profile, app icon, favicons, transparent logos, video watermark |
| `concepts/` | The five first-round concepts, in black |
| `source/` | Python that draws everything |

**Which monogram:** `display` at 120 px and taller, `text` from 40 to 120 px, `micro` under 40 px. Use `wordmark-small` when the name is under about 400 px wide.

**Colour:** Ink `#0F1115`, Bone `#F3F1EC`. Only the apostrophe takes the accent: Champagne `#C7A76C` on dark, Bronze `#9A7430` on light. In one colour, everything is black or white.

**Rebuild:** `pip install fonttools skia-pathops shapely numpy brotli uharfbuzz`; unpack the npm packages `@fontsource/{bodoni-moda,jost,italiana,hanken-grotesk,amiri}` into `$FONTS/<name>/`; then in `source/` run `JOBS=/tmp/jobs.json python3 export.py && node png.js /tmp/jobs.json ..` (needs Playwright).

The final monogram and wordmark are drawn from scratch. First-round concepts 1, 3, 4 and 5 use open-licence fonts (SIL OFL).
