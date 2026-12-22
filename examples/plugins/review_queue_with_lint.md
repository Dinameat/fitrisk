# FitRisk review queue (synthetic demo)

> All rows are FICTIONAL. Scores are review-priority points from transparent rules,
> not probabilities, and nothing here is an approval. A person decides every row.


Config fingerprint `fba528225a33`; tolerance adjustments off.

| Row | Status | Score | Evidence coverage |
|---|---|---|---|
| SYN-SWT-03/L | Flag for human review | 5.6 | higher |
| SYN-TEE-01/L | Flag for human review | 5.1 | higher |
| SYN-OVR-02/XL | Flag for human review | 3.8 | medium |
| SYN-OVR-02/L | Flag for human review | 2.5 | low |
| SYN-SWT-03/S | Signals below flag threshold | 1.5 | higher |
| SYN-OVR-02/M | Signals below flag threshold | 1 | medium |
| SYN-SWT-03/M | Inputs incomplete: review the data | 1 | low |
| SYN-SWT-03/XL | Signals below flag threshold | 1 | medium |
| SYN-TEE-01/M | Signals below flag threshold | 1 | higher |
| SYN-TEE-01/XL | Signals below flag threshold | 1 | medium |
| SYN-OVR-02/S | No rule triggered (not an approval) | 0 | medium |
| SYN-TEE-01/S | No rule triggered (not an approval) | 0 | higher |

## SYN-SWT-03/L: Flag for human review
Score 5.6 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `measured_grade_nonmonotonic` [length] +1.5: measured 67.9 cm is not larger than M (68.4 cm)
- `out_of_tolerance` [length] +3.1: measured 67.9 vs spec 70.0 (-2.1 cm) exceeds ±1 cm tolerance (2.1x)
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1.5 cm grade step, so neighbouring sizes can overlap

Illustrative label (not expert-validated): review

## SYN-TEE-01/L: Flag for human review
Score 5.1 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `out_of_tolerance` [chest] +2.6: measured 55.6 vs spec 54.0 (+1.6 cm) exceeds ±1 cm tolerance (1.6x)
- `feedback_skew` [overall] +1.5: 19 of 48 permissioned responses (40%) say too large
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±0.5 cm (1 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Illustrative label (not expert-validated): review

## SYN-OVR-02/XL: Flag for human review
Score 3.8 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers:
- `out_of_tolerance` [length] +2.8: measured 81.8 vs spec 80.0 (+1.8 cm) exceeds ±1 cm tolerance (1.8x)
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): review

## SYN-OVR-02/L: Flag for human review
Score 2.5 (points, not a probability). Evidence coverage: **low**, 1 point(s) of measure could not be checked.

Drivers:
- `spec_grade_inconsistent` [chest] +1.5: spec step from M is +4.5 cm; declared grade is +3.0 cm
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- sleeve_measured: missing (blocks tolerance check)
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): review

## SYN-SWT-03/S: Signals below flag threshold
Score 1.5 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `feedback_skew` [overall] +1.5: 12 of 30 permissioned responses (40%) say too small

Illustrative label (not expert-validated): review

## SYN-OVR-02/M: Signals below flag threshold
Score 1 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers:
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-SWT-03/M: Inputs incomplete: review the data
Score 1 (points, not a probability). Evidence coverage: **low**, 1 point(s) of measure could not be checked.

Drivers:
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1.5 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- chest_tol: missing (blocks tolerance check)

Illustrative label (not expert-validated): no_concern

## SYN-SWT-03/XL: Signals below flag threshold
Score 1 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers:
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 1.5 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- feedback_*: inconsistent counts (too_small 7 + too_large 6 > n 10) (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/M: Signals below flag threshold
Score 1 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers:
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±0.5 cm (1 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/XL: Signals below flag threshold
Score 1 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers:
- `custom:sizes_can_overlap` [length] +0.5: tolerance band ±1 cm (2 cm wide) is at least the 2 cm grade step, so neighbouring sizes can overlap
- `custom:sizes_can_overlap` [sleeve] +0.5: tolerance band ±0.5 cm (1 cm wide) is at least the 1 cm grade step, so neighbouring sizes can overlap

Missing or inconsistent data:
- feedback_n: only 12 responses (< 30); not scored (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-OVR-02/S: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **medium**, all measurement checks evaluable; no usable feedback.

Drivers: none triggered with the data provided.

Missing or inconsistent data:
- feedback_permission: 'unknown': feedback excluded (blocks feedback check)

Illustrative label (not expert-validated): no_concern

## SYN-TEE-01/S: No rule triggered (not an approval)
Score 0 (points, not a probability). Evidence coverage: **higher**, all measurement checks and permissioned feedback were evaluable.

Drivers: none triggered with the data provided.

Illustrative label (not expert-validated): no_concern
