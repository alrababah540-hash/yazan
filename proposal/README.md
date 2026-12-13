# Aura Home — UAE Real Estate Investment Proposal (companion notes)

**Status:** indicative analysis, data as of 13 Dec 2026. This is not an offer, and it guarantees no return.
**Client deck (26 slides, 16:9, exports to PDF/PPTX):** https://claude.ai/artifact/A9uLCEKXRFyfNZrqN9rXKU

| File | Purpose |
|---|---|
| `model.py` → `results.json` | Cash-flow model: fees, cash timeline, break-even, return on invested cash, IRR (XIRR), Wilds promotion NPV |
| `matrix.py` | Decision matrix with disclosed weights and weighting sensitivities |
| `build_map.py` | Regional map from OSM-derived coastline (ODbL); project pins are approximate |

Re-run: `python3 proposal/model.py && python3 proposal/matrix.py`

## Gaps that must be closed before any decision
1. **No official quotations were found** in the shared files. We use published "from" prices for one illustrative unit per project.
2. **SAMANA project names are unconfirmed.** The candidates are Samana Hills South 3 (Project 1) and Samana South Haven (Project 2). The developer page lists SHS3 as **sold out**, so it is resale or assignment only.
3. **The Wilds promotion (5% down, 4% DLD fee waived) appears only in broker adverts.** We found no expiry or eligibility terms.
4. Handover dates conflict across listings (The Wilds: Q2 2029 vs Q2 2030).

## One-page executive summary
| | Naseem AlJurf | The Wilds Residences | SAMANA P1* | SAMANA P2* |
|---|---|---|---|---|
| Developer | IMKAN | Aldar × Dubai Holding | Samana | Samana |
| Illustrative unit | 1BR AED 1,204,393 | 1BR AED 1,600,000 | 1BR AED 998,889 | Studio AED 630,000 |
| Cash today | 144,527 | 84,200 (promo) | 193,989 | 92,400 |
| First 12 months (cum.) | 1,228,481 | 516,200 | 293,878 | 123,900 |
| Cash by handover | 1,228,481 | 1,604,200 | 403,756 | 659,400 |
| Owed after handover | 0 | 0 | 639,289 (to Apr 2034) | 0 |
| Break-even resale at handover | +4.5% | +2.6% | +7.1% | +7.6% |
| 5-yr hold IRR, base (range) | 4.3% (−0.1–7.3) | 4.4% (0.5–7.2) | 5.6% (0.0–9.1) | 4.5% (0.6–7.0) |
| Weighted score (balanced) | 5.2 | 6.9 | 6.5 | 6.2 |
| Best fit | Lifestyle / own use | Capital preservation | Low cash before keys | Entry-level rental yield |

**Key findings**
- **No universal winner.** The Wilds and SAMANA P1 nearly tie under balanced weights. The leader changes with the objective.
- **Flipping at handover loses money** in a flat market for every project, once fees and selling costs are counted.
- **In the base case, holding returns about 4–6% a year.** That is near or below a 6% opportunity cost, so the case to buy rests on the client's goal or on price growth.
- **The Wilds promotion is worth about AED 66k in NPV terms at 6%.** Of that, AED 64k is the fee waiver and only about AED 2.3k comes from the deferral. It counts only if the price matches the standard price list.
- **SAMANA P1 is leveraged.** A 10% value fall at handover costs 41% of the cash invested.

## Conditional recommendation (pending budget, horizon, liquidity, risk tolerance)
| Objective | Primary · alternative | Commitment | Changes if… |
|---|---|---|---|
| Preserve capital | The Wilds · Naseem | AED 1.60M by mid-2029 | Promotion expires, or handover is 2030 |
| Rental income | SAMANA P2 · P1 | AED 0.66M by mid-2029 | Dubai South rents fall more than 15% |
| Little cash now | SAMANA P1 · P2 | AED 0.40M by keys, then ~120k/yr | Income is not stable to 2034 |
| Live in it | Naseem · The Wilds | AED 1.23M within 12 months | Handover moves or price exceeds budget |
| Quick profit | None advised | — | Verified resale premiums appear |

Assumptions, sources and payment schedules are in deck appendices A–C and in `model.py`.
