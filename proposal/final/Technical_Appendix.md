# Technical Appendix — UAE Real Estate Investment Proposal, December 2026

This appendix supports the 22-slide proposal. It explains the method, lists every assumption, and shows the payment schedules and results behind each number. The full calculations are in `Financial_Workbook_Dec2026.xlsx`, and the model is `proposal/model_v2.py`, which writes `results_v2.json`.

## 1. Method

One model is applied the same way to all four projects.

**Settings**
- **Booking date:** 15 January 2027 for every project, so that cash timing can be compared.
- **Price growth:** applied to the purchase price from booking.
  - Conservative: 0% a year
  - Base: 4% a year
  - Optimistic: 8% a year
- **Rent:** starts at handover and grows 2% a year.

**Costs deducted from rent**
- Vacancy: 8% of gross rent.
- Management: 5% of gross rent.
- Service charge: AED per sq ft as listed in section 2 (an estimate).

**Selling costs:** 2% of the sale price plus AED 5,000.

**Fees:** shown separately from the price.
- Dubai: 4% DLD fee plus AED 4,200 admin.
- Abu Dhabi: 2% registration fee (estimate).
- The Wilds: DLD fee waived under Aldar's offer, admin fee only.

**Yields**
- Gross yield = annual rent ÷ price.
- Net yield = (rent − vacancy − management − service charge) ÷ (price + fees).

**Exit strategies**
- **B — Sell at keys:** profit after all payments, fees, rebate and selling costs.
- **C — Rent 5 years after keys, then sell:** internal rate of return (IRR) on all dated cash flows.
- **D — Rent 10 years after keys, then sell:** IRR, same basis as C.

**Break-even at keys:** the price rise from booking to handover needed for strategy B to show zero profit.

**Rent cover:** net or gross rent in a year ÷ instalments due in that year after keys. This applies only to projects with payments after keys.

**No mortgage is modelled.** Payments due at or after keys are assumed to be paid in cash.

## 2. Project inputs

| | Naseem AlJurf | The Wilds | Downtown One | South Haven 2 |
|---|---|---|---|---|
| Unit | 1BR | 1BR, 86.40 m² | 2BR, unit 1605 | Studio |
| Price (AED) | 1,204,393 | 1,673,700 | 1,549,000 | 644,000 |
| Size (sq ft) | 909 (within 807–1,141 range) | 930 | 943.67 | 400 (assumed) |
| Fees on booking (AED) | 24,088 (2%, est.) | 4,200 (DLD waived) | 66,160 (4% + 4,200) | 29,960 (4% + 4,200) |
| Rebate at handover | — | 33,474 (2%) | — | — |
| Handover | Dec 2027 | Jun 2030 | Dec 2029 | ≈ Dec 2029 (est.) |
| Rent: conservative / base / optimistic (AED a year) | 60k / 72k / 84k | 75k / 85k / 95k | 85k / 100k / 115k | 37k / 42k / 45k |
| Service charge (AED per sq ft, est.) | 15 | 18 | 16 | 14 |
| Basis | Listing price; IMKAN 60/40 plan | Aldar sales offer, 9 Nov 2026 | SAMANA offer SO-563279, 11 Dec 2026 | Launch "from" price; typical SAMANA plan |

## 3. Payment schedules (each totals 100% of price)

**Naseem AlJurf**
- 10% at booking
- 12.5% at months 2, 5, 8 and 10
- 40% on handover, Dec 2027
- Total: 10 + 50 + 40 = 100%

**The Wilds**
- 10% at booking
- 5% each quarter from Dec 2027 to Sep 2029 (8 payments, 40% in all)
- 50% on handover, Jun 2030
- Total: 10 + 40 + 50 = 100%

**Downtown One**
- 10% down payment
- 1% a month for 70 months
- 5% extra at months 6, 12, 18 and 24
- Total: 10 + 70 + 20 = 100%
- 65% is paid by Dec 2029 and 35% after keys. The last payment is in Nov 2032.

**South Haven 2** (estimate)
- 15% at booking
- 5% at month 6 and 5% at month 12
- 1% a month for 75 months
- Total: 15 + 10 + 75 = 100%
- 60% is paid by Dec 2029 and 40% after keys. The last payment is in Apr 2033.

The dated schedules are in the workbook, sheet *Payment schedules*, with a SUMIF total for each project.

## 4. Results

| | Naseem | Wilds | Downtown One | South Haven 2 |
|---|---|---|---|---|
| Cash today incl. fees | 144,527 | 171,570 | 221,060 | 126,560 |
| Cash by keys | 1,228,481 (100%) | 1,677,900 (100%) | 1,073,010 (65%) | 416,360 (60%) |
| Owed after keys | 0 | 0 | 542,150 | 257,600 |
| Break-even rise to sell at keys | 4.5% | 0.6% | 6.7% | 7.6% |
| Gross yield (cons / base / opt) | 5.0 / 6.0 / 7.0% | 4.5 / 5.1 / 5.7% | 5.5 / 6.5 / 7.4% | 5.8 / 6.5 / 7.0% |
| Net yield, base | 4.0% | 3.4% | 4.5% | 4.6% |
| B: sell at keys, profit (cons / base / opt) | −53k / −10k / +33k | −9k / +226k / +484k | −102k / +82k / +280k | −48k / +29k / +111k |
| C: rent 5 yrs then sell, IRR (cons / base / opt) | 2.3 / 7.2 / 12.1% | 2.5 / 8.0 / 13.6% | 2.3 / 7.8 / 13.3% | 2.5 / 8.0 / 13.2% |
| Rent cover after keys, base (gross / net) | n/a | n/a | 54% / 39% | 54% / 40% |

**Correction to the earlier proposal.** The first version said that rent "covers much of the instalments". It does not. For Downtown One, base-case rent of about AED 100k a year compares with about AED 186k a year of payments after keys. The same pattern holds for South Haven 2: about 42k of rent against 77k of payments.

## 5. The Wilds promotion (Aldar offer, 9 Nov 2026)

**Genuine cash savings**
- 4% DLD fee waived: AED 66,948.
- 2% rebate at handover: AED 33,474.
- Total: about AED 100,422, or 6.0% of the price.

**Other items**
- **1-year service-charge (AMC) waiver:** worth about AED 16,700, based on our AED 18/sq ft estimate.
- **1-year DLP waiver:** the offer states no value, so ask Aldar.
- **Deferral, not a discount:** the 50/50 plan puts AED 836,850 at handover in Jun 2030.

The offer is subject to availability and not binding until the SPA.

## 6. Limits

- These are scenarios, not forecasts. Rents for Downtown One and South Haven 2 have no completed nearby stock to compare against.
- The South Haven 2 price, plan, size and handover date are estimates, because the brochure states none of them.
- The Naseem price is a market listing, not a developer offer.
- Mortgages, taxes outside the UAE, and furnishing costs are excluded.
