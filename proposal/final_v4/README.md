# UAE Investment Proposal, v4 (13 Dec 2026)

The live deck at https://claude.ai/artifact/7fnLCVTLTefmkospk24kCc was restored to the original v3 (28 slides) at the owner’s request. This v4 version is kept here only (PDFs and `deck_source/`).
Unit prices and payment plans are in a separate deck: see `../units/`.

## Deliverables
| File | What it is |
|---|---|
| `UAE_Investment_Proposal_v4_Dec2026.pdf` | Client-facing deck, 32 slides |
| `UAE_Investment_Proposal_v4_Technical_Appendix.pdf` | Appendix A1–A6 |
| `Financial_Model_v4.xlsx` | Workbook with live formulas; blue cells are inputs (built by `../model/build_xlsx.py`, checked by `../model/verify_xlsx.py`) |
| `Source_Register_v4.md` | Sources, evidence type, verification dates |
| `Missing_Data_Checklist_v4.md` | What to obtain before a booking decision |
| `Change_Log_v4.md` | Slide-by-slide changes and corrections |
| `deck_source/project/` | Artifact source (deck.json, deck.css, slides/*.html) |
| `tools/v4.py` | Generator: reads `../model/results_v4.json`, needs `v3.py` beside it for shared layouts |

## Rebuild order
1. `python3 ../model/model_v4.py` writes `results_v4.json`.
2. `python3 ../model/build_xlsx.py && python3 ../model/verify_xlsx.py` (should report 0 mismatches).
3. Run the generator `tools/v4.py` (paths inside point to the working scratchpad), render with `tools/shot4.js`, and export with `tools/pdf.js`.

No number in the deck is typed by hand. All come from the model, so changing an input and rebuilding updates the deck.
