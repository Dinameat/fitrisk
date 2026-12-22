# Baseline method (v0.3)

The baseline is four deterministic rules. Each rule that fires adds points and a plain-language
driver. All parameters live in `fitrisk/config.py` and are **assumptions**, not calibrated values.

| Rule | Fires when | Points (default) |
|---|---|---|
| Out of tolerance | `|measured - spec| / tolerance > 1` | 2 + min(2, ratio - 1) |
| Near tolerance edge | ratio between 0.8 and 1.0 | 0.5 |
| Spec grade inconsistent | spec step from previous size differs from declared grade by > 0.5 cm | 1.5 |
| Measured grade non-monotonic | measured value is not larger than the previous size's | 1.5 |
| Feedback skew | permission is `yes`, n >= 30, counts consistent, and >= 30% say too small or too large | 1.5 |

## Points of measure by category (v0.2)

| Category | Points of measure checked |
|---|---|
| knit_top, woven_top | chest, length, sleeve |
| bottom | waist, hip, inseam |
| dress | chest, waist, length |

These sets are illustrative defaults in `config.CATEGORY_POMS`; a brand replaces them with its
own measurement manual. An unknown category, a style with mixed categories, or a required
measurement missing from the file is reported as a data issue. Values for a measurement the
category doesn't use are reported and ignored.

## Statuses

| Status | Meaning |
|---|---|
| `flag_for_human_review` | score >= 2.0 |
| `data_incomplete_review_inputs` | below 2.0 and a measurement or grading input is missing or invalid |
| `signals_below_flag_threshold` | some driver fired, but below 2.0 |
| `no_rule_triggered` | nothing fired **with the data provided**. This is not an approval |

## Score

The score is **review-priority points**: a unitless sum used only to order the queue. It is not a
probability, a likelihood of returns, or a quality grade. Two rows with the same score are not
equally risky in any measured sense.

## Evidence coverage (the "confidence" label)

Coverage describes **how much of the input the rules could evaluate**, not how likely a flag is to
be right:

- `higher`: all measurement checks and permissioned feedback evaluable
- `medium`: all measurement checks evaluable, no usable feedback
- `low`: one point of measure or another required input missing
- `very low`: two or more points of measure missing

## Data handling rules

- Missing values are reported, never imputed.
- Feedback with permission `no` or `unknown` is excluded and the exclusion is reported.
- Feedback with impossible counts (too_small + too_large > n) is excluded and reported.
- Feedback with n < 30 is reported but not scored.
- Malformed input (missing columns, non-numeric values, bad permission values, duplicate
  style/size) is rejected outright.

## Optional tolerance adjustments (v0.3, off by default)

Turned on with `"adjustments_enabled": true` in a brand config. When on, the tolerance used by
the tolerance rules becomes:

```
effective_tol = tol
              x (1 + stretch_tol_factor x min(stretch_pct, stretch_cap_pct) / 100)   # chest, waist, hip only
              x fit_intent_tol_multiplier[fit_intent]                                 # slim 0.9, regular 1.0, relaxed 1.1
```

- Every adjusted driver prints the base tolerance, each factor and the result.
- Missing or negative stretch, or a fit intent with no multiplier, is reported and that factor is
  skipped. Nothing is guessed.
- The factors are assumptions for discussion, not garment engineering guidance.

## Brand config files (v0.3)

`python -m fitrisk.cli data.csv --config brand.json`. Any `BaselineConfig` field can be set;
keys starting with `_` are comments. Unknown keys, wrong types and out-of-range values are
rejected. A config can never allow feedback whose permission isn't `yes`.
See `examples/brand_config.example.json`.

## Reproducibility

Every report prints a 12-character config fingerprint (SHA-256 of all parameters). Same
fingerprint and same input file means the same output.

## Sensitivity (v0.3)

`--sensitivity` moves each of `watch_ratio`, `grade_abs_tol_cm`, `feedback_min_n`,
`feedback_skew_share` and `flag_threshold` by ±10%, one at a time, and lists every row whose
status changes. It shows which flags hinge on a hand-picked number. It doesn't show which number
is right.
