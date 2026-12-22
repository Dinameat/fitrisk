# Positioning: an open, explainable fit-risk linter for tech packs

## The landscape (as of December 2026, from vendors' own public pages)

| Area | Examples | Typical approach |
|---|---|---|
| Consumer size advice and virtual try-on | True Fit, Fit Analytics, Bold Metrics, Easysize | Large proprietary shopper, purchase and return datasets |
| 3D pattern and fit simulation | CLO, Browzwear, Optitex, Style3D | Physics simulation on avatars; AI-assisted drafting and stitching |
| Automatic pattern correction | Nabla Labs | Simulation across body populations, returns corrected DXF |
| Pre-production fit and returns prediction | Fit Collective (Maeve AI), SAIZ, Naiz, Euveka, Vicari, Returnalyze | Proprietary AI on returns, reviews, tester or robot-mannequin data |

Common traits: closed models, dependence on consumer or returns data, and commercial claims
about return reduction.

## Where FitRisk is different

1. **Needs no consumer data.** Works from the brand's own specs and sample measurements, so a
   small or new brand can use it on day one.
2. **Every flag is explainable.** Each driver traces to an input value and a written rule; human
   decisions are logged beside it.
3. **Open source.** Rules, thresholds and tests are public and reviewable.
4. **Complements other tools.** It can act as a transparent second opinion next to CAD and
   black-box tools, not a replacement for them.
5. **Supplier consistency.** Compares sample measurements across factories for systematic bias.
6. **Honest claims.** Nothing is claimed beyond what a documented evaluation shows.

## What FitRisk deliberately is not
Virtual try-on, consumer size advice, automatic pattern correction, or production sign-off.

This comparison is based on public vendor pages and is not an independent market study.
