# Evaluation protocol (Phase 6, draft, to be frozen before any results are seen)

## 1. Question
On brand-authorized data, does the FitRisk baseline help reviewers find the style/size rows
that expert reviewers judge need action before production, and at what cost in reviewer time
and false alarms?

This protocol **cannot** support claims about returns, consumer fit or sales. Those would need a
different study.

## 2. What is compared
- **A. FitRisk baseline** with a frozen config (fingerprint recorded before labelling starts).
- **B. Current practice**: the brand's existing review process, run without FitRisk.
- No learned model is evaluated in this phase.

## 3. Reference labels ("expert judgment")
- At least 2 independent expert reviewers (technical design / fit) per row, blind to FitRisk
  output and to each other.
- Label per row: `needs action` / `no action` / `cannot judge (data)`, plus a short reason.
- Disagreements go to a third expert; report raw agreement and Cohen's kappa **before**
  adjudication. If kappa is low, report that first: the reference itself is uncertain.
- Experts' labels are judgments, not ground truth; say so in every result.

## 4. Sample
- Target: all style/size rows from [N] styles across at least [3] categories and [2] seasons.
- Write down the sample and exclusions **before** running FitRisk. No dropping rows afterwards.
- Report the category, fit intent and sample-stage mix, and what the sample doesn't cover.

## 5. Metrics (pre-registered)
Primary:
- Of rows experts label `needs action`, the share FitRisk flags (sensitivity), with 95% CI.
- Of rows FitRisk flags, the share experts label `needs action` (precision), with 95% CI.

Secondary:
- Same two metrics per category and per rule.
- Rows marked `data incomplete` by FitRisk vs `cannot judge` by experts.
- Reviewer minutes per row with and without the FitRisk queue (if B is timed).
- Stability: results under the ±10% sensitivity configs.

Confidence intervals: Wilson intervals for proportions; with small samples, report counts, not
only percentages.

## 6. Failure analysis (required)
- Every expert `needs action` row FitRisk missed, with the reason.
- A sample of false alarms, with the reason.
- Rows where evidence coverage was `low` / `very low`, and how they behaved.

## 7. Decision rules (set before results)
- If primary metrics don't beat current practice with CIs that exclude no difference, FitRisk
  stays a demo and no performance claim is made.
- Any later threshold tuning needs a **new, separate** sample to report results on.

## 8. Reporting
- Publish a method card: data description (no brand data), config fingerprint, sample,
  metrics with CIs, failure cases, limitations, and exactly what may and may not be claimed.
- Brand approves wording of anything public (see data agreement, section 6).

## 9. Ethics and data
Only data accepted through `docs/DATA_INTAKE_CHECKLIST.md`. Feedback, if used, aggregated with
the agreed minimum cell size. No personal data.

## Freeze record
```
protocol version:            frozen on:
config fingerprint:          sample list hash:
expert reviewers (roles):    signed off by:
```
