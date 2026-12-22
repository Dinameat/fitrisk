"""Baseline rule parameters.

Every number here is an ASSUMPTION chosen for an educational demo. None has been
calibrated against real production outcomes, returns, or expert review. Change
them in one place, and the tests document how each one behaves.
"""
from dataclasses import dataclass, field

# Points of measure (POMs) checked for each garment category, in centimetres.
# These sets are illustrative starting points, not an industry standard; a brand
# replaces them with its own measurement manual.
CATEGORY_POMS = {
    "knit_top": ("chest", "length", "sleeve"),
    "woven_top": ("chest", "length", "sleeve"),
    "bottom": ("waist", "hip", "inseam"),
    "dress": ("chest", "waist", "length"),
}

# Kept for backward compatibility with v0.1 imports.
POINTS_OF_MEASURE = CATEGORY_POMS["knit_top"]


@dataclass(frozen=True)
class BaselineConfig:
    category_poms: dict = field(default_factory=lambda: dict(CATEGORY_POMS))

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

    # v0.3 optional tolerance adjustments. OFF by default. When on, each
    # adjustment is shown next to the driver it changed. Both are assumptions.
    adjustments_enabled: bool = False
    # Circumference POMs get extra tolerance for stretch fabric:
    # effective_tol = tol * (1 + stretch_tol_factor * min(stretch_pct, stretch_cap_pct) / 100)
    stretch_poms: tuple = ("chest", "waist", "hip")
    stretch_tol_factor: float = 2.0
    stretch_cap_pct: float = 20.0
    # Fit intent multiplies tolerance (slim garments are judged more tightly).
    fit_intent_tol_multiplier: dict = field(
        default_factory=lambda: {"slim": 0.9, "regular": 1.0, "relaxed": 1.1})

    # v0.5 brand-specific extra rules, by registered name (see fitrisk/rules.py).
    extra_rules: tuple = ()

    def poms_for(self, category):
        return self.category_poms.get(category)


DEFAULT_CONFIG = BaselineConfig()
