# Makers District: source analysis

Phase 2, 2026-12-08. Every statement below names its source (paths under `sources/`) and its status, using the platform's five statuses (`confirmed`, `measured`, `estimated`, `conceptual`, `placeholder`). No geometry has been built yet.

## 1. Source inventory

All originals are stored read-only and hashed in `sources/manifest.json`; `studio verify makers-district` reports 14 files and no problems.

| source | what it is | usefulness |
|---|---|---|
| `model_videos/model_video_2026-12-08_11-21-44.mp4` | 23 s high-angle pass along the whole physical model, portrait 576×1024 after rotation, WhatsApp-compressed | **Main geometric source.** All 46 extracted frames are sharp, none duplicated, and every one registered in the reconstruction. |
| `model_photos/model_photo_1999.jpg` … `_2010.jpg` (12) | close photos of the physical model, 960×1280, no EXIF | Detail references for building form and landscape. Strong depth-of-field blur (tilt-shift look) makes them weak for measurement: only 5 of 12 registered (2002, 2004, 2005, 2006, 2009). |
| `brochures/IMKAN_Sunstone_E-Brochure_Eng.pdf` (59 pp., Oct 2025) | developer's marketing brochure for **Sunstone**, one building in Makers District | Names, location context, an aerial render with labelled zones (p9), a skyline render (p7), and Sunstone unit floor plans (pp28–52). Its own disclaimer (p59): *"All renderings, floorplans, features and specifications are conceptual only and subject to change. All above drawings are not to scale … based on draft schematic designs."* |

The reference gallery is at `gallery/index.html`; with the dashboard running, open `/projects/makers-district/gallery/`. It has the 12 photos, 46 frames and 59 brochure pages, each captioned with the source id a fact can cite.

## 2. What the brochure states

| fact | status | source |
|---|---|---|
| Developer: IMKAN | confirmed | `brochures/IMKAN_Sunstone_E-Brochure_Eng.pdf#p3`, `#p58` |
| Makers District is a mixed-use waterfront community on Al Reem Island, Abu Dhabi: residential towers, single-floor and duplex townhouses, retail and F&B | confirmed (as the developer's description) | `#p9` |
| Sunstone sits "on the edge of Makers District", facing the Arabian Gulf | confirmed | `#p3` |
| Named zones on the aerial render: Sunstone, Pixel, Pixel Plaza, Makers Promenade, Makers Padel Courts, Makers District Beach | confirmed (names); **positions are conceptual** (marketing render, not a plan) | `#p9` |
| Makers Promenade stretches about 1 km along the waterfront and is climate-controlled | confirmed (as stated; approximate) | `#p11` |
| Location map: Makers District at the north-east edge of Al Reem Island, facing Saadiyat | conceptual (marketing map, no scale or coordinates) | `#p6` |
| Sunstone apartment types: 1, 2, 3 and 4 bedrooms, including sky suites and duplexes, with room dimensions | conceptual: *"draft schematic designs … not to scale"* | `#p28`–`#p52` |
| Sunstone tower form (render) | conceptual | `#p3`, `#p7`, `#p12` |

The brochure gives **no** building heights, floor counts, site dimensions, coordinates or masterplan drawing.

## 3. What the physical model shows

The model sits on a rectangular table. Elements visible in the video and photos are listed below. Positions are only measured once scale and alignment exist (section 4); until then, every identification is `estimated`.

| id | element | evidence | status |
|---|---|---|---|
| WF | **Waterfront strip:** a row of towers on podiums along the long water edge, with a beach and promenade in front (green cycle path and canopies visible) | video f_00007–f_00024; photos 1999, 2000, 2001, 2005 | estimated |
| ST | **Sunstone (identification):** twin slabs joined at the top, a lower slab with a roof pool, bronze/dark podium base, curved balcony bands. This matches the brochure render. | photo 2000 vs brochure `#p3` | estimated (visual match) |
| SP | **Southern point:** twin twisted towers on a shared podium; a stacked tower with stepped "boxes" lit gold; a wavy-facade tower; beach clubs, two pools, a ring-shaped pier, rock breakwaters; "KAN" letters at the water's edge (IMKAN sign) | video f_00025–f_00046; photos 2005, 2006, 2007, 2008, 2009, 2010 | estimated |
| PX | **Pixel cluster:** about 7 grey grid-facade towers with stepped lower blocks, a mosque, a playground and a padel/sports court | photos 2002, 2003, 2004; SfM plan view (7 square footprints) | estimated; name per brochure `#p9` zone label |
| PK | **Parks:** two large lawns between Pixel and the main road | photos 2002, 2003, 2004; video f_00001 | estimated |
| RD | **Roads:** a curved main boulevard with a central median and tree rows, a roundabout and drop-offs at the twisted-tower podium | photos 2002, 2009, 2010; video f_00001–f_00010 | estimated |
| NB | **North end:** ring-shaped basin and road loops with pier-like structures (shown white or unbuilt on the model) | video f_00001–f_00006 | estimated; possibly context, not part of the development (open question) |
| BG | Background buildings on screens and in the gallery (e.g. a Louvre-dome image) | photos 1999, 2005 | **not part of the model**: ignore |

Not shown by any source: real heights, floor counts, footprint dimensions, building names other than Sunstone and the zone labels, interiors, materials beyond what the model and renders show.

## 4. Reconstruction result so far (`studio run makers-district reconstruct`)

- **Registration:** 51 of 58 images; 14,510 points; mean reprojection error 0.50 px; mean track length 5.4.
- **Base plane:** the model's table, found automatically (5,136 points within tolerance). The plan views are `renders/sfm_plan_height.png` and `renders/sfm_plan_color.png`.
- **Readable in the plan:**
  - the waterfront tower footprints along one long edge;
  - the 7 Pixel footprints;
  - the southern twin towers;
  - the curved boulevard and the ring roads.
- **Units:** extent 5.88 × 3.69 **SfM units** (aspect 1.59). This is **arbitrary scale**. Turning it into metres needs either the model scale plus one physical dimension of the model, or a masterplan dimension (see `open_questions.md`).
- **Height data:** relative heights between buildings are measurable in the same units. The glass and acrylic towers are sparsely covered by points, so their heights need checking in frames before they become `measured` facts.

So the video is good enough to measure relative positions and footprints of the visible buildings, but real-world dimensions are not yet possible.
