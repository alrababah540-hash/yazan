# Marsa View Residences: drive times (checked 2026-12-30)

Start point: Makers District entrance, 54.4152 E, 24.5063 N.

| Destination | In the film | IMKAN fact sheet (9 Dec 2026) | OSRM, no traffic | Distance | Status |
|---|---|---|---|---|---|
| Al Maryah Island (ADGM / Galleria) | 10 min | not listed | 7.2 min | 4.8 km | **Needs a timed check** (OSRM rounded up) |
| Louvre Abu Dhabi | 20 min | 20 min | 10.1 min | 6.9 km | Developer figure |
| Downtown Abu Dhabi (World Trade Center) | 20 min | 20 min | 11.6 min | 8.1 km | Developer figure |
| Zayed International Airport, Terminal A | 30 min | 30 min | 28.2 min | 34.6 km | Developer figure |

- **Time of day:** neither source states one. OSRM ignores traffic. The fact sheet gives no time or method.
- **Sources:** `TeaserFactsheet_MarsaView 3.pdf`, page 3 (client's Google Drive); router.project-osrm.org (OpenStreetMap data, ODbL).

## Position and model
- Three towers placed by fitting the IMKAN sales-model trace to the seven built Pixel towers in Overture (rms 4.2 m). Estimated, not from a plot plan.
- 27 storeys, first of three planned towers (WAM, 11 Dec 2026). Tower plan sizes and spacing solved from the fact-sheet render.
- Overture 2026-12-16: 29,088 buildings in the scene. 3,771 have a mapped height or floor count; the rest are estimated.
- Louvre and Zayed National Museum are simplified shapes.

## Rebuild the stills
`python3 tools/location/pull_overture.py <type> <dir>` → `python3 tools/location/fetch_routes.py routes.json` → `python3 tools/location/prep_city.py <dir> routes.json data/location` → `node render/render_location.js --dir out --stills 3.5,9,12,21.5,27.2,31.5`

## Concept 2, "The Pearl"
Same facts, towers and hero camera; ivory daylight model, contour-band sea, brass route, one pearl. The sea bands show distance from the shore, not measured depth. Brass rings are decoration, not travel-time zones.
`python3 tools/location/prep_pearl.py data/location data/location_pearl` → `python3 tools/location/hero_plate.py <fact-sheet render> scene/location_pearl/assets/hero_comp.jpg` → `node render/render_location.js --scene location_pearl --dir out --stills 3.5,9,12,21.5,27.2,31.5`
