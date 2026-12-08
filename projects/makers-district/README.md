# Makers District

| | |
|---|---|
| Project id | `makers-district` |
| Developer | IMKAN |
| Location | Abu Dhabi, United Arab Emirates |
| Type | mixed-use |
| Created | 2026-12-08 |

Workspace created by Real Estate 3D Studio. Configuration: `project.json`. Status: `python3 -m studio status makers-district`.

## Layout
| path | what | in git |
|---|---|---|
| `sources/` | original reference material, read-only, hashed in `manifest.json` | manifest only |
| `site.json` | site layout: boundary, building positions, roads, pools, water, landscape (provenance facts) | yes |
| `buildings/<ID>.json` | one spec per building (provenance facts) | yes |
| `work/` | intermediate data: extracted video frames, reconstruction | no |
| `models/` | Blender files and raw GLB | no |
| `export/` | optimised GLB + validation report | report only |
| `renders/`, `videos/` | stills and cinematic videos | no |
| `scenes/walkthrough.json` | viewer / walkthrough / fly-through settings | yes |
| `interiors/` | interiors, only from supplied floor plans | yes |
| `docs/` | provenance report, open questions, decisions | yes |
| `logs/` | pipeline status and history | no |

## Rules
- Originals in `sources/` are never edited or overwritten.
- Every number in `site.json` and `buildings/*.json` is a fact with a status: confirmed, measured, estimated or placeholder.
- No floor plans or interiors are invented.
