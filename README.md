# FitRisk (v0.5, educational concept demo)

**An open, explainable fit-risk linter for apparel tech packs.** See `docs/POSITIONING.md`.

FitRisk is a narrowly scoped **B2B review assistant** for apparel product teams. It reads
brand-authorized garment specifications and sample measurements, plus optional fit feedback
that was lawfully collected and permissioned, and lists **style/size rows that merit human
review before production**. For every row it shows the drivers, the missing or inconsistent
inputs, and how much of the evidence the rules could actually see.

**Human review is the decision point.** FitRisk never approves, signs off, or corrects anything.

## Status

- See `docs/ROADMAP.md` for the phased plan and its gates.
- Synthetic-only. The 12-row CSV in `data/` and the small files in `examples/` are fictional. Its `illustrative_label` column is
  illustrative, not expert-validated.
- v0.5 adds a generic tech-pack size-chart importer, a supplier (factory) measurement
  comparison, and brand plugin rules. It builds on a transparent, rule-based baseline with category-specific points of measure,
  optional documented tolerance adjustments, per-brand JSON configs, config fingerprints and a
  threshold sensitivity report, and a reviewer workflow (decisions with rationale in a
  hash-chained audit log, plus a read-only HTML queue view), in plain Python (no dependencies beyond pytest).
- No model or database is implemented. The only UI is a static, read-only HTML page.
- No performance, accuracy, fit-improvement, or return-reduction claims are made. See
  `docs/LIMITATIONS.md`.

## Quick start

```bash
python -m fitrisk.cli data/synthetic_fit_specs.csv            # print review queue
python -m fitrisk.cli data/synthetic_fit_specs.csv --md out.md --json out.json
python -m fitrisk.cli data/synthetic_fit_specs.csv --config examples/brand_config.example.json --sensitivity
# reviewer workflow: see docs/REVIEW_WORKFLOW.md
python -m fitrisk.review status --queue examples/review_queue.json --log examples/example_decisions.jsonl
# v0.5
python -m fitrisk.importers --spec examples/techpack/spec_sheet.csv --measured examples/techpack/measured_sheet.csv \
    --source-note "FICTIONAL - example" --out rows.csv
python -m fitrisk.suppliers --rows data/synthetic_fit_specs.csv --samples examples/suppliers/samples.csv
python -m fitrisk.cli data/synthetic_fit_specs.csv --plugin examples/plugins/spec_lint.py \
    --config examples/plugins/lint_config.json
pip install pytest && python -m pytest -q                   # 72 tests
```

## Layout

```
data/synthetic_fit_specs.csv   12 fictional style/size rows
fitrisk/config.py              every rule parameter, in one place, marked as assumptions
fitrisk/data.py                schema + validation (rejects, never silently repairs)
fitrisk/baseline.py            4 rules -> drivers, data issues, review-priority score, coverage
fitrisk/config_io.py           brand JSON configs, validation, fingerprint
fitrisk/sensitivity.py         ±10% threshold sensitivity
fitrisk/review.py              record human decisions; append-only, hash-chained log
fitrisk/html_view.py           static read-only HTML queue view
fitrisk/importers.py           generic tech-pack size chart -> FitRisk rows
fitrisk/suppliers.py           supplier sample comparison (out of tolerance, systematic bias)
fitrisk/rules.py               brand plugin rules registry
fitrisk/report.py              markdown review queue
fitrisk/cli.py                 command line entry point
tests/                         behavioural tests for each rule and guardrail
examples/                      generated review queue from the synthetic data
docs/                          scope, method, schema, limitations, roadmap, review workflow,
                               data intake checklist, agreement template, evaluation protocol
```

## Out of scope (by design)

Virtual try-on, consumer size advice, automatic pattern correction, production sign-off,
and any use of publicly downloadable third-party datasets as FitRisk inputs.
