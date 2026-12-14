# Available units, prices & payment plans — December 2026

Companion deck to the main investment proposal (kept separate; the main deck is unchanged).

- Live deck (Slides artifact, private to the owner): https://claude.ai/artifact/URYPTxjQ7ybRGg8aVK2oFU
- PDF: `Available_Units_Prices_Payment_Plans_Dec2026.pdf` (17 pages)
- `parse_availability.py` → `availability.json`: 1 BR and 2 BR units from the IMKAN Al Jurf list, the Aldar price book (inventory 30 Oct 2026) and the SAMANA inventory (7 Dec 2026)
- `model_units.py` → `results_units.json`: cash schedule, yield, rent coverage and returns for seven sample units (lowest-priced 1 BR / 2 BR per project), same method as `../model/model_v4.py`
- `tools/units.py`: deck generator (run from the scratch workspace with v3/v4 helpers); `tools/reblob.py` maps image ids to the new artifact's uploads

Open points: South Haven 2 plan assumed (SAMANA standard); Naseem areas not on the list and rents assumed; The Wilds offer (10/40/50, DLD waived, 2% rebate) vs price-book factsheet (65/35, 5% down); inventory changes daily.
