"""Baseline rule parameters.

Every number here is an ASSUMPTION chosen for an educational demo. None has been
calibrated against real production outcomes, returns, or expert review. Change
them in one place, and the tests document how each one behaves.
"""
from dataclasses import dataclass, field

POINTS_OF_MEASURE = ("chest", "length", "sleeve")


@dataclass(frozen=True)
class BaselineConfig:
    # Points of measure (POMs) the baseline checks. Values are in centimetres.
    poms: tuple = POINTS_OF_MEASURE

    # Rule 1: measured vs spec, scaled by the brand's own tolerance.
    # ratio = |measured - spec| / tolerance
    watch_ratio: float = 0.8          # within tolerance but close to the edge
    watch_points: float = 0.5
    out_of_tol_base_points: float = 2.0
    out_of_tol_extra_cap: float = 2.0  # extra points = min(cap, ratio - 1)

    # Rule 2: spec grading. Actual spec step from the previous size vs the
    # declared grade increment for this size.
    grade_abs_tol_cm: float = 0.5
    grade_points: float = 1.5

    # Rule 3: measured sample grading. A measured value that does not increase
    # over the previous size's measured value is a grading inconsistency.
    nonmonotonic_points: float = 1.5

    # Rule 4: optional fit feedback. Used ONLY when feedback_permission == "yes".
    feedback_min_n: int = 30
    feedback_skew_share: float = 0.30
    feedback_points: float = 1.5

    # Decision support thresholds (NOT approval thresholds).
    flag_threshold: float = 2.0

    allowed_permissions: tuple = field(default=("yes",))


DEFAULT_CONFIG = BaselineConfig()
