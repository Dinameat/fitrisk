# FitRisk phased plan

FitRisk is built in gated phases. A phase starts only when the previous phase's exit criteria
are met. Phases 0-4 are synthetic-only. No phase adds virtual try-on, consumer size advice,
automatic pattern correction, or production sign-off. Human review stays the decision point
throughout.

Status key: done, in progress, planned, gated.

---

## Phase 0: Scope and guardrails (done, v0.1)
**Goal:** a written, testable definition of what FitRisk is and is not.
- Scope, out-of-scope list, data policy, limitations (`README.md`, `docs/LIMITATIONS.md`)
- 12-row fictional dataset with illustrative labels
- Tests that lock the guardrails in (no "approved" status; unpermissioned feedback never used)

**Exit:** guardrails are enforced in code and tests, not only in docs.

## Phase 1: Transparent rule baseline (done, v0.1)
**Goal:** the simplest useful review queue that anyone can check by hand.
- Four rules: tolerance, spec grading, measured grading, permissioned feedback skew
- Drivers, missing or inconsistent data, and evidence coverage for every row
- Review-priority points, explicitly not a probability
- CLI and markdown/JSON report

**Exit:** every output can be traced to an input value and a rule parameter.

## Phase 2: Category-specific measurement (done, v0.2)
**Goal:** the baseline checks the right measurements for each garment type.
- Points of measure discovered from the file; per-category sets (tops, bottoms, dresses)
- Unknown categories, missing measurement columns and mixed-category styles reported as data issues
- Values for measurements a category doesn't use are reported and ignored
- Brands can override measurement sets in config

**Exit:** tests cover each category path; v0.1 output on the demo data is unchanged.

## Phase 3: Explicit adjustments and brand config (done, v0.3)
**Goal:** make the remaining hidden judgment calls visible and configurable.
- Fabric stretch and fit intent as documented, optional tolerance adjustments (off by default)
- Per-brand config file (JSON) instead of code defaults, validated on load
- Config fingerprint printed in every report so results are reproducible
- Sensitivity report: which flags change if a threshold moves by ±10%

**Exit:** two different configs on the same data give explainable, diffable results.

## Phase 4: Reviewer workflow (done, v0.4)
**Goal:** support the human decision without making it.
- Record each reviewer's decision, rationale and timestamp beside the flag
  (accept flag, dismiss flag, request remeasure, request data)
- Simple read-only web view of the queue, drivers and data gaps (still synthetic data)
- Audit log: inputs, config version, rule output, human decision
- No "approve for production" action anywhere in the tool

**Exit:** a reviewer can work the full synthetic queue and every decision is attributable.

## Phase 4b: Linter features (in progress, v0.5)
**Goal:** make FitRisk the open, explainable linter for tech packs (see `docs/POSITIONING.md`).
- Generic tech-pack size-chart importer with a POM alias table; unknown POMs reported, grades
  never derived from the spec itself
- Supplier comparison: out-of-tolerance counts and systematic bias per factory, no ranking
- Brand plugin rules with validated output, included in the config fingerprint
- Next: CAD/PLM export adapters, but only once real sample exports are available to test against

**Exit:** each feature runs end to end on fictional example files and is covered by tests.

## Phase 5: Data governance readiness (gated; drafts ready)
**Goal:** be able to accept real data responsibly before touching any.
- Data intake checklist: brand authorization for specs and measurements, documented lawful
  collection and permission for feedback, retention and deletion rules
- Per-dataset provenance record; inputs without it are rejected
- Privacy review: feedback stays aggregated; no consumer-level data
- Publicly downloadable third-party datasets remain excluded

Drafts: `docs/DATA_INTAKE_CHECKLIST.md`, `docs/DATA_AGREEMENT_TEMPLATE.md` (needs counsel review).

**Gate:** signed data agreement with at least one brand partner.

## Phase 6: Pilot and evaluation design (gated; draft protocol ready)
**Goal:** find out whether the baseline is useful, with honest measurement.
- Written evaluation protocol before seeing results (metrics, sample, comparison)
- Expert reviewers label a representative, permissioned sample independently
- Measure agreement, missed issues and reviewer time; report uncertainty and failure cases
- Publish a model/method card with what was and wasn't shown
- Draft: `docs/EVALUATION_PROTOCOL.md` (freeze before any results are seen)

**Gate:** evaluation results reviewed. Only then may any performance claim be made, scoped
exactly to what was measured.

## Phase 7: Learned models (gated, optional)
**Goal:** only if Phase 6 shows the rules leave value on the table.
- Any learned model is compared against the rule baseline on the same protocol
- Calibration is shown before anything is called a probability
- Explanations stay at least as clear as the rule drivers

**Gate:** documented improvement over the baseline on held-out, permissioned data.

---

## Never in scope
Virtual try-on, consumer size recommendations, automatic pattern correction, production
sign-off, and claims about accuracy, fit improvement or return reduction that haven't been
earned through Phase 6.
