# Phase 1 — Audit of the existing proposal (v1, 26 slides, Aura-branded)

Audited 13 Dec 2026 against the source deck, `model.py`, `strategies.py`, and official IMKAN pages fetched today.
Severity: **Critical** = misleading or wrong figure; **Major** = hurts comprehension or credibility; **Minor** = polish.

## 1. Design failures

| # | Issue | Where | Severity | Fix in v2 |
|---|---|---|---|---|
| D1 | Brokerage identity everywhere: Aura name, slogan, emerald `#0B3B2D` and gold `#C9A961` palette | All slides, cover | Critical (brief) | Brand-neutral; warm white, limestone, taupe, graphite and charcoal |
| D2 | Cover uses a generic Dubai skyline banner (`/_blob/6d20…`) | Cover | Major | One authentic architectural image; banner retired |
| D3 | 15 of 26 slides are tables. The same row/column grid repeats from snapshot through matrix. | A, D, E×4, G, I, J, K, L, M, App. | Major | Tables only where comparison needs them; others become charts, timelines, plans and images |
| D4 | No project imagery: four project profiles are text-only | E1–E4 | Major | Official renders and floor plans per project (IMKAN collected; Aldar/SAMANA pending brochures) |
| D5 | Same dark/light alternation and card style on every slide; no visual rhythm | Deck-wide | Major | Varied layouts: full-bleed image, split, data-led, single statement |
| D6 | Dense slides (200–490 words); several need >60 s to read | capital 489w, locations 474w, scenarios 285w, basics-offplan 279w | Major | 10–15 s rule: one message per slide, ≤60 visible words, detail moves to notes/appendix |
| D7 | Long footnotes and disclaimers on most slides | Deck-wide | Minor | One status tag beside each claim; one disclosure page in the appendix |

## 2. Content failures

| # | Issue | Severity | Fix |
|---|---|---|---|
| C1 | Opens with "How to read this proposal" (an evidence-label legend), the brief's prohibited assumptions-first opening | Major | Lead with the investment overview; legend moves to the appendix |
| C2 | SAMANA P1 and P2 shown as *candidate* names (Samana Hills South 3, Samana South Haven). That is guessing. | Critical (brief) | "SAMANA — Dubai South, Project 1/2" until the offer documents name them |
| C3 | SAMANA P1 candidate is marked **sold out** on the developer page, yet it was modelled at launch price | Critical | Model only after a quotation for an available unit |
| C4 | Basics section (off-plan, returns glossary) occupies 2 slides before any project appears | Minor | Folded into "Investment options" (slide 03) |
| C5 | Decision matrix with 1–10 scores and an "insufficient evidence" criterion scored 5 for all | Major | Replaced by a qualitative fit grid; no unsupported numeric scores (brief) |
| C6 | Risk slide rates Low/Medium/High without stated evidence | Major | Risk vs opportunity with the evidence beside each item |
| C7 | Handover dates unverified: Naseem Dec 2027 and Wilds Jun 2029 (also reported as 2030) | Major | Shown as "developer-stated" or "to confirm" beside the date |

## 3. Financial inconsistencies (verified by recalculation)

| # | Finding | Old figure | Correct statement | Severity |
|---|---|---|---|---|
| F1 | **Rent vs instalment overstated** (SAMANA P1) | "Rent can cover much of the ~AED 120k-a-year instalments" | AED 57,000 ÷ AED 119,867 (12% × 998,889) = **47.5% gross**. After 13% vacancy/management and ~AED 9.8k service charge, net rent ≈ AED 39.8k = **33% of instalments**. The investor funds ≈ AED 80k a year from other income for ~5⅓ years (64 monthly payments after handover, to Apr 2034). | Critical |
| F2 | **Two models, two answers.** Deck (`model.py`) uses +10% total value over 5 years; strategy memo (`strategies.py`) uses 5% a year (+28%). | Naseem 5-yr IRR 4.3% (deck) vs 8.2% (memo); Wilds 4.4% vs 7.6% | One model, one set of growth bands, shown as ranges | Critical |
| F3 | Unit sizes assumed (909 / 800 / 700 / 450 sq ft), so every price per sq ft is derived from an assumption | AED 1,325 / 2,000 / 1,427 / 1,400 psf | Official IMKAN brochure: 1BR total sellable **807–1,141 sq ft**; 909 sits inside but is not a quoted unit. Replace all four with quoted units. | Major |
| F4 | Price and fees mixed in "total cost"; Naseem fee basis (ADREC 2%) unconfirmed | Total cost 1,228,481 | Show price, registration fee, admin fee and service charge as separate lines | Major |
| F5 | Gross yield shown alongside net returns without consistent labelling | Snapshot | Gross and net always paired and labelled | Major |
| F6 | Wilds promotion: the NPV benefit is AED 66,277, of which AED 64,000 is the DLD waiver and only AED 2,277 comes from deferral | Old slide stated this correctly | Keep, but mark as **unverified** (broker adverts only) and never as confirmed | Major |
| F7 | Schedules checked: each sums to 100% (Naseem 10+50+40; Wilds 10+55+35 and promo 5+5+55+35; P1 15+10+75; P2 10+5+5+5+75) | — | OK. Re-run once official plans arrive. Naseem's official page lists 4 plans (60:40, 40:60, 50:50, 70:30) plus 100% upfront at a special rate. | Pass |
| F8 | Break-even resale: Naseem +4.5%, Wilds promo +2.6%, standard +6.7%, P1 +7.1%, P2 +7.6% | — | Arithmetic correct for its inputs. Inputs are provisional. | Pass (provisional) |
| F9 | Flip IRRs are extreme because short holds annualise small numbers (e.g. Naseem optimistic flip IRR 35%) | Scenarios | Show profit and return on cash for flips; IRR only for holds ≥3 years | Major |

## 4. Unverified information still in the deck

- The Wilds promotion (5% down, DLD waiver): broker adverts only.
- Rents: Naseem (no comparable stock in AlJurf) and Wilds (Majan asking rents only).
- Handover dates for all four projects.
- SAMANA project identities, availability and payment plans.
- Resale and assignment rules (typical 30–40% paid plus NOC). These are not project-specific.
- IMKAN ownership ("reported as" Abu Dhabi Capital Group); no audited IMKAN or Samana accounts.

## 5. Missing visual assets

| Asset | Status |
|---|---|
| Naseem AlJurf renders, aerial, interiors, 1BR plan, IMKAN logo | **Collected** from imkan.ae (official, 2025–26) |
| The Wilds renders, plans, Aldar logo | Missing. aldar.com is not reachable from this workspace, and the brochure is needed. |
| SAMANA P1/P2 renders, plans, logo | Missing. Brochures are needed and the projects must be named first. |
| Developer completed-project photos (Aldar, Samana, IMKAN) | Partial. Licensed photos are being sourced. |
| Authentic cover photograph | Being sourced (licensed, non-skyline) |

## 6. Missing client information

Investment budget and maximum cash today · financing (cash or mortgage) · horizon · objective (income, growth, use) · emergency reserve · residency/Golden Visa interest · nationality (for financing and fees) · risk tolerance · whether the client will live in the unit.
