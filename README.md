# FitRisk (v1.0.0a1 demo, educational concept)

**Created by Dina Torabi** — GitHub: [@Dinameat](https://github.com/Dinameat)

> **Attribution:** This project was designed and built by Dina Torabi. If you reuse or adapt the code, please keep this credit and link back to [@Dinameat/fitrisk](https://github.com/Dinameat/fitrisk). Released under the [GNU GPL v3.0 or later](LICENSE): modified versions must stay open source under the same license and keep the author's name.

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

## 5-minute quick start (fictional data only)

Needs Python 3.11 or newer. No dependencies beyond pytest.

```bash
git clone https://github.com/Dinameat/fitrisk.git && cd fitrisk
python -m pip install -e ".[test]"
```

1. **See the review queue** for 12 fictional style/size rows:

   ```bash
   fitrisk data/synthetic_fit_specs.csv
   ```

   Each row gets a status (a review priority, never an approval), its drivers, any missing
   or inconsistent inputs, and how much of the evidence the rules could see.

2. **Open the read-only HTML view** with example reviewer decisions:

   ```bash
   fitrisk-html --queue examples/review_queue.json --log examples/example_decisions.jsonl --out queue.html
   ```

3. **Record a decision** (approval-like words are rejected by design):

   ```bash
   cp examples/example_decisions.jsonl my_log.jsonl
   fitrisk-review record --queue examples/review_queue.json --log my_log.jsonl \
       --row SYN-TEE-01/L --decision request_remeasure --reviewer "Demo Reviewer" \
       --rationale "Chest 1.6 cm over spec; remeasure before deciding"
   fitrisk-review status --queue examples/review_queue.json --log my_log.jsonl
   ```

4. **Try a brand config and the ±10% sensitivity report:**

   ```bash
   fitrisk data/synthetic_fit_specs.csv --config examples/brand_config.example.json --sensitivity
   ```

5. **Import a tech-pack size chart, compare suppliers, add a plugin rule:**

   ```bash
   fitrisk-import --spec examples/techpack/spec_sheet.csv --measured examples/techpack/measured_sheet.csv \
       --source-note "FICTIONAL - example" --out rows.csv
   fitrisk-suppliers --rows data/synthetic_fit_specs.csv --samples examples/suppliers/samples.csv
   fitrisk data/synthetic_fit_specs.csv --plugin examples/plugins/spec_lint.py \
       --config examples/plugins/lint_config.json
   ```

   Plugins run Python code. Only load files you trust.

Run the tests with `python -m pytest -q`. The `python -m fitrisk.cli ...` form still works
without installing.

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

## Author & License

Created by **Dina Torabi** ([@Dinameat](https://github.com/Dinameat)). Licensed under the [GNU General Public License v3.0 or later](LICENSE) (GPL-3.0-or-later). You may use, modify and share it, including commercially, but any copy or modified version must keep the copyright notice and credit to Dina Torabi, and anything you distribute based on it must stay under the same GPL license with its source code available. You may not claim you wrote it or remove the author's name.
