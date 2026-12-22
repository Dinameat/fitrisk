# FitRisk review queue (synthetic demo)

> All rows are FICTIONAL. Scores are review-priority points from transparent rules,
> not probabilities, and nothing here is an approval. A person decides every row.


Config fingerprint `8eaa6e77752b`; tolerance adjustments ON (stretch and fit intent; shown in each driver).

| Row | Status | Score | Evidence coverage |
|---|---|---|---|
| SYN-SWT-03/L | Flag for human review | 4.83 | higher |
| SYN-TEE-01/L | Flag for human review | 3.95 | higher |
| SYN-OVR-02/XL | Flag for human review | 2.64 | medium |
| SYN-OVR-02/L | Inputs incomplete: review the data | 1.5 | low |
| SYN-SWT-03/S | Signals below flag threshold | 1.5 | higher |
| SYN-OVR-02/M | No rule triggered (not an approval) | 0 | medium |
| SYN-OVR-02/S | No rule triggered (not an approval) | 0 | medium |
| SYN-SWT-03/M | Inputs incomplete: review the data | 0 | low |
| SYN-SWT-03/XL | No rule triggered (not an approval) | 0 | medium |
| SYN-TEE-01/M | No rule triggered (not an approval) | 0 | higher |
| SYN-TEE-01/S | No rule triggered (not an approval) | 0 | higher |
| SYN-TEE-01/XL | No rule triggered (not an approval) | 0 | medium |

## SYN-SWT-03/L: Flag for human review
Score 4.83 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `measured_grade_nonmonotonic` [length] +1.5: measured 67.9 cm is not larger than M (68.4 cm)
- `out_of_tolerance` [length] +3.33: measured 67.9 vs spec 70.0 (-2.1 cm) exceeds ±0.90 cm adjusted tolerance (1 cm base, slim fit x0.9) (2.3x)

Illustrative label (not expert-validated): review

## SYN-TEE-01/L: Flag for human review
Score 3.95 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `out_of_tolerance` [chest] +2.45: measured 55.6 vs spec 54.0 (+1.6 cm) exceeds ±1.10 cm adjusted tolerance (1 cm base, stretch 5% x1.10) (1.5x)
- `feedback_skew` [overall] +1.5: 19 of 48 permissioned responses (40%) say too large

Illustrative label (not expert-validated): review

## SYN-OVR-02/XL: Flag for human review
Score 2.64 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers:
- `out_of_tolerance` [length] +2.64: measured 81.8 vs spec 80.0 (+1.8 cm) exceeds ±1.10 cm adjusted tolerance (1 cm base, relaxed fit x1.1) (1.6x)

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): review

## SYN-OVR-02/L: Inputs incomplete: review the data
Score 1.5 (points, not a probability). Evidence coverage: **low**, 1 point(s) of measure could not be checked.

Drivers:
- `spec_grade_inconsistent` [chest] +1.5: spec step from M is +4.5 cm; declared grade is +3.0 cm

Missing or inconsistent data:
- sleeve_measured: missing (blocks tolerance check)
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): review

## SYN-SWT-03/S: Signals below flag threshold
Score 1.5 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `feedback_skew` [overall] +1.5: 12 of 30 permissioned responses (40%) say too small

Illustrative label (not expert-validated): review

## SYN-OVR-02/M: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-OVR-02/S: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-SWT-03/M: Inputs incomplete: review the data
Score 0 (points, not a probability). Evidence coverage: **low**, 1 point(s) of measure could not be checked.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- chest_tol: missing (blocks tolerance check)

Illustrative label (not expert-validated): no_concern

## SYN-SWT-03/XL: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- feedback_*: inconsistent counts (too_small 7 + too_large 6 > n 10) (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/M: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers: none triggered with the data provided.

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/S: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers: none triggered with the data provided.

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/XL: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- feedback_n: only 12 responses (< 30); not scored (blocks feedback check)

Illustrative label (not expert-validated): no_concern


## Sensitivity (each parameter moved ±10%, one at a time)

| Parameter | Value | Row | Status change |
|---|---|---|---|
| feedback_min_n | 30 → 33 | SYN-SWT-03/S | signals_below_flag_threshold → no_rule_triggered |

Rows listed here sit close to a hand-picked threshold; weigh them with extra care.