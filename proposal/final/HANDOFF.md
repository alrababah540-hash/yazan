# Handoff: UAE investment proposal (Dec 2026)

Advisor: Yazan Al Jalamneh, Expora Realty, 050 500 4472. Replies to the advisor are in Arabic; the deck is in English.

## Deliverables (this folder)
- `UAE_Investment_Proposal_Dec2026.pdf`: edition 1, 27 slides (white, sea-teal, sand; Plus Jakarta Sans + Inter).
- `UAE_Investment_Proposal_Dec2026_Edition2.pdf`: edition 2, same content, different look (stone, black, brick red; Schibsted Grotesk; square corners, hairline frames).
- Live deck (edition 1): https://claude.ai/artifact/7fnLCVTLTefmkospk24kCc (slides artifact, slug 3601080c-9d3c-4939-8c59-0f74d83f03d5).
- `Project_Fact_Sheet.md`, `Source_Register.md`, `Missing_Info_Checklist.md`.

## Sources of the deck
- `deck_source/project/`: edition 1 slide files (deck.json, deck.css, slides/*.html). Images are `/_blob/<id>` uploads on the artifact.
- `deck_source_edition2/project/`: edition 2 slide files.
- `tools/v3.py` generates edition 1 (all text lives there). `tools/theme2.py` makes edition 2 from edition 1.
- `tools/pdf.js` renders a PDF (env PROJ = project folder, OUT = output path). `tools/shot4.js` screenshots and checks overflow.
- `tools/blobmap.json` maps blob ids to local image files; brochure photos are in `assets/photos/`.
  The tools expect a scratch folder layout (`final/project`, `img/`); adjust the S path at the top of each script.

## Rules the advisor set
- No specific units or unit prices; talk about each project as a whole.
- Only projects with developer availability. Don't guess SAMANA project names; don't swap the four projects.
- Advisor-set facts: Naseem 40/60 plan, completion Q2–Q3 2028; Wilds offer "2% discount, no DLD fees"; both SAMANA projects 80-month plans; Gold Line passes close to The Wilds; Naseem is the only apartment project in a villa community, beach access with crystal-clear water, next to SHA Emirates (first SHA in the UAE and Middle East).
- The recommendation is by budget or goal, never a single project.
- No AI-generated images presented as project renders.

## Slide order (27)
cover, overview, map, growth, developers,
area-aljurf, naseem-a, naseem-g, naseem-dev, naseem-b,
wilds-a, area-wilds, wilds-g, wilds-dev, wilds-b,
area-jebelali, dt1-a, dt1-g, dt1-b,
area-dubaisouth, sh2-a, sh2-g, sh2-b,
compare, cash, recommend, contact
