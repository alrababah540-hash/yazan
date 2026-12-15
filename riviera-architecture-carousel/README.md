# Riviera Residences: Architecture & Design carousel

A 7-slide Instagram carousel at 1080 × 1350 (4:5), in a dark cinematic style built from the official *Riviera Residences Lifestyle Presentation*.

## Folders

| Folder | Contents |
|---|---|
| `slides/` | The 7 final PNGs, the slide 07 **template** (shows where your branding goes), `00-carousel-preview.png` (grid) and `00-carousel-strip.png` (the swipe sequence) |
| `originals/` | All 98 images extracted from the PDF, unedited. Names are `i-<page>-<n>`; a few are masks or shadows used by the PDF layout |
| `source/` | `arch.py` (the editable design file) and the fonts it uses (Cormorant Garamond and Montserrat, SIL Open Font License) |

## Which PDF image is on each slide

| Slide | Headline | Source image (PDF page) |
|---|---|---|
| 01 | Architecture that makes a statement. | `i-009-019`: the towers at dusk (p. 9) |
| 02 | Designed to stand apart. | `i-028-047`: façade seen from below (p. 28); detail crop from `i-005-013` (p. 5) |
| 03 | Inspired by the pearl. | `i-004-011`: mother-of-pearl shell; `i-004-012`: opening an oyster (p. 4) |
| 04 | Vision behind the form. | Team names as written on p. 50; ghosted façade `i-028-047` |
| 05 | An elevated expression of waterfront living. | `i-043-066`: Sky Villa terrace and pool (p. 43) |
| 06 | Every detail. Thoughtfully composed. | `i-005-013`: tower façade over the water (p. 5); unit sizes from p. 28 |
| 07 | More than a residence. An architectural statement. | `i-039-062`: stepped Sky Villa terraces at night (p. 39) |

Edits to the images are tonal only: exposure, contrast, colour grading, vignette and fine grain, plus crops that keep the proportions (uniform scaling). No building geometry was changed, and nothing was generated or invented.

## Adding your branding to slide 07

Open `source/arch.py` and fill these in at the top:

```python
AGENT_NAME = 'YOUR NAME'
AGENT_LINE = 'Property Consultant  ·  +971 …  ·  @handle'
AGENT_LOGO = '/path/to/logo.png'   # optional, transparent PNG
```

Then run `python3 arch.py` inside `source/` (it needs Python 3 with Pillow and NumPy). Every slide is re-exported to `slides/`. To render a single slide, run `python3 arch.py 7`.

Each slide is its own function (`s01` … `s07`), so headlines, crops (`fx`, `fy`, `zoom`) and the grade settings can all be changed there.

## Suggested caption

Architecture that makes a statement.

Riviera Residences on Al Reem Island, Abu Dhabi, designed by Herzog & de Meuron. Its mother-of-pearl-inspired façades reinterpret Abu Dhabi's pearl-diving heritage, with cascading terraces opening to the sea, the skyline and the sky.

Architecture: Herzog & de Meuron · Consulting: DAR · Landscape: Michel Desvigne Paysagiste · Developer: MERED

#RivieraResidences #HerzogDeMeuron #AlReemIsland #AbuDhabi #ArchitectureAndDesign #LuxuryArchitecture #WaterfrontLiving #AbuDhabiRealEstate

---

## Version 2: alternate photography (`slides-v2/`)

The same 7-slide story and design system, made with different photos from the PDF. Edit it in `source/arch_v2.py` (same settings as `arch.py`).

| Slide | Source image (PDF page) |
|---|---|
| 01 | `i-008-016`: stepped Sky Villa terraces lit at night, with the skyline (p. 8) |
| 02 | `i-012-022`: the tower façade above the pool gardens (p. 12); detail crop from `i-011-021` (p. 11) |
| 03 | `i-004-012`: opening the oyster (main); `i-004-011`: mother-of-pearl (inset) (p. 4) |
| 04 | `i-050-091`: the MERED lobby, ghosted (p. 50) |
| 05 | `i-034-056`: Bay Villa terrace opening onto the lagoon (p. 34) |
| 06 | `i-035-057`: villa living room in the evening (p. 35) |
| 07 | `i-007-015`: both towers and the marina from the air (p. 7) |
