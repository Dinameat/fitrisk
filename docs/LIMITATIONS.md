# Limitations and assumptions

## What this demo is not

- Not validated. No representative, licensed or permissioned data has been used, and no
  evaluation has been run. No accuracy, performance, fit-improvement, or return-reduction claim
  can be made, and none is.
- Not a probability. Scores order a review queue; they are not calibrated.
- Not an approval. `no_rule_triggered` means only that these four rules did not fire on the
  inputs given.
- Not virtual try-on, consumer size advice, automatic pattern correction, or production sign-off.

## Known limitations of the baseline

- Category measurement sets (tops, bottoms, dresses) are illustrative defaults, not an industry
  standard. The public demo data only covers tops.
- Rule weights (2, 1.5, 0.5) and thresholds (0.8x tolerance, 0.5 cm grade, n >= 30, 30% skew,
  score 2.0) are hand-picked assumptions.
- Stretch and fit-intent adjustments (off by default) are simple multipliers chosen for
  illustration; real fabric behaviour depends on construction, direction and recovery.
- Sensitivity checks move one parameter at a time; combined shifts aren't explored.
- Rules are independent and additive; interactions (e.g. stretch offsetting a tight chest) are
  ignored.
- Feedback is reduced to too small / too large counts; it says nothing about which point of
  measure caused the issue, and survey wording, sample bias, and timing are unknown.
- Grading checks compare adjacent sizes only and assume `size_rank` is correct.
- A single measured sample per size is assumed; sample-to-sample variation is not modelled.

## Reviewer workflow limits (v0.4)

- Reviewer names are typed in, not authenticated. There is no access control.
- The hash-chained log is tamper-evident, not tamper-proof: someone with file access can rewrite
  the whole chain. Real use needs signed or server-held records.
- The log is a local file; concurrent writers are not supported.

## v0.5 feature limits

- The importer reads one generic size-chart layout. It is not a CLO, Browzwear or PLM adapter.
- The POM alias table is a small illustrative list; unmatched descriptions are skipped.
- Supplier bias uses a simple same-direction rule (n >= 3, mean >= 50% of tolerance). It doesn't
  model measurement error between people or tools, and it never rates a supplier.
- Plugin files run Python code. Only load plugins you wrote or reviewed.

## Data policy

- The public demo uses only `data/synthetic_fit_specs.csv`, which is fictional.
- `illustrative_label` values are illustrative and must not be used as ground truth.
- Publicly downloadable third-party datasets are **not** authorized FitRisk inputs, even for
  testing, unless a brand authorizes and licenses them in writing.
- Real inputs require brand authorization for specs and measurements, and documented lawful
  collection and permission for any fit feedback.
