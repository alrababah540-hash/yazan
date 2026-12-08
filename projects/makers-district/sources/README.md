# sources/ — original reference material (read-only)

Add files only with `python3 -m studio ingest <project> <category> <file>` (or the dashboard upload).
Ingest copies the file here, records its SHA-256 in `manifest.json` and makes it read-only.
Existing names are never overwritten. `python3 -m studio verify <project>` re-checks every hash.

| folder | contents |
|---|---|
| masterplans/ | masterplans, site plans, plot plans |
| drawings/ | elevations, sections, floor plans |
| model_videos/ | videos of the physical scale model |
| model_photos/ | photographs of the physical scale model |
| brochures/ | developer brochures and renders |
| references/ | anything else (site photos, material samples, specs) |

Facts in `site.json` / `buildings/*.json` cite a source by its path under `sources/`, e.g.
`"source": "masterplans/site_plan.pdf#p2"`.
