"""Transparent rule-based review-priority baseline.

Output is a REVIEW PRIORITY SCORE: an unitless sum of rule points that orders
style/size rows for human review. It is NOT a probability, NOT a prediction of
returns or fit outcomes, and NOT an approval. A row with no flag has simply not
tripped any rule given the data provided.
"""
from collections import defaultdict
from dataclasses import dataclass, field, asdict

from .config import DEFAULT_CONFIG, BaselineConfig
from .rules import run_rule

FLAG = "flag_for_human_review"
DATA = "data_incomplete_review_inputs"
WATCH = "signals_below_flag_threshold"
NONE = "no_rule_triggered"  # deliberately not "approved" / "pass"


INFO_ONLY = ("feedback check", "nothing (ignored)", "adjustment")


@dataclass
class Driver:
    rule: str
    pom: str
    points: float
    detail: str


@dataclass
class DataIssue:
    field: str
    issue: str
    blocks: str  # which rule could not be evaluated


@dataclass
class Assessment:
    key: str
    style_id: str
    size: str
    score: float
    status: str
    confidence: str
    confidence_reason: str
    drivers: list = field(default_factory=list)
    data_issues: list = field(default_factory=list)
    feedback_used: bool = False
    illustrative_label: str = ""

    def to_dict(self):
        d = asdict(self)
        d["score_meaning"] = "review priority points; not a probability"
        return d


def _check_pom(row, pom, cfg, drivers, issues):
    if pom not in row.pom:
        issues.append(DataIssue(f"{pom}_*", "point of measure not provided in input file", "tolerance check"))
        return False
    v = row.pom[pom]
    evaluable = True
    for fld in ("spec", "measured", "tol"):
        if v[fld] is None:
            issues.append(DataIssue(f"{pom}_{fld}", "missing", "tolerance check"))
            evaluable = False
    if v["tol"] is not None and v["tol"] <= 0:
        issues.append(DataIssue(f"{pom}_tol", "non-positive tolerance", "tolerance check"))
        evaluable = False
    if not evaluable:
        return False
    tol, note = effective_tolerance(row, pom, v["tol"], cfg, issues)
    tol_txt = f"±{v['tol']:g} cm tolerance" if note is None else f"±{tol:.2f} cm adjusted tolerance ({note})"
    dev = v["measured"] - v["spec"]
    ratio = abs(dev) / tol
    if ratio > 1:
        pts = cfg.out_of_tol_base_points + min(cfg.out_of_tol_extra_cap, ratio - 1)
        drivers.append(Driver("out_of_tolerance", pom, round(pts, 2),
                              f"measured {v['measured']} vs spec {v['spec']} ({dev:+.1f} cm) "
                              f"exceeds {tol_txt} ({ratio:.1f}x)"))
    elif ratio >= cfg.watch_ratio:
        drivers.append(Driver("near_tolerance_edge", pom, cfg.watch_points,
                              f"measured {dev:+.1f} cm from spec, {ratio:.0%} of {tol_txt}"))
    return True


def effective_tolerance(row, pom, tol, cfg, issues):
    """Return (tolerance used, explanation or None). Unchanged unless adjustments are enabled."""
    if not cfg.adjustments_enabled:
        return tol, None
    factor, parts = 1.0, []
    if pom in cfg.stretch_poms:
        if row.fabric_stretch_pct is None:
            _once(issues, DataIssue("fabric_stretch_pct", "missing; stretch adjustment not applied", "adjustment"))
        elif row.fabric_stretch_pct < 0:
            _once(issues, DataIssue("fabric_stretch_pct", "negative; stretch adjustment not applied", "adjustment"))
        elif row.fabric_stretch_pct > 0:
            s = min(row.fabric_stretch_pct, cfg.stretch_cap_pct)
            f = 1 + cfg.stretch_tol_factor * s / 100
            factor *= f
            parts.append(f"stretch {row.fabric_stretch_pct:g}% x{f:.2f}")
    m = cfg.fit_intent_tol_multiplier.get(row.fit_intent)
    if m is None:
        _once(issues, DataIssue("fit_intent", f"'{row.fit_intent}' has no configured multiplier; not applied",
                                "adjustment"))
    elif m != 1.0:
        factor *= m
        parts.append(f"{row.fit_intent} fit x{m:g}")
    if not parts:
        return tol, None
    return tol * factor, f"{tol:g} cm base, " + ", ".join(parts)


def _once(issues, issue):
    if not any(i.field == issue.field and i.issue == issue.issue for i in issues):
        issues.append(issue)


def _check_grading(rows_by_style, cfg, out_drivers, out_issues):
    """Rules 2 and 3 compare each size with the next smaller size of the same style."""
    for style, rows in rows_by_style.items():
        rows = sorted(rows, key=lambda r: r.size_rank)
        categories = {r.category for r in rows}
        if len(categories) != 1:
            for r in rows:
                out_issues[r.key].append(DataIssue("category", f"style has mixed categories {sorted(categories)}",
                                                   "grading checks"))
            continue
        style_poms = [p for p in (cfg.poms_for(rows[0].category) or ()) if p in rows[0].pom]
        ranks = [r.size_rank for r in rows]
        if len(set(ranks)) != len(ranks):
            for r in rows:
                out_issues[r.key].append(DataIssue("size_rank", "duplicate size_rank in style", "grading checks"))
            continue
        for prev, cur in zip(rows, rows[1:]):
            for pom in style_poms:
                p, c = prev.pom[pom], cur.pom[pom]
                # Rule 2: spec grading vs declared grade
                if p["spec"] is not None and c["spec"] is not None:
                    if c["grade"] is None:
                        out_issues[cur.key].append(DataIssue(f"{pom}_grade", "missing declared grade", "spec grading check"))
                    else:
                        step = c["spec"] - p["spec"]
                        if abs(step - c["grade"]) > cfg.grade_abs_tol_cm:
                            out_drivers[cur.key].append(Driver(
                                "spec_grade_inconsistent", pom, cfg.grade_points,
                                f"spec step from {prev.size} is {step:+.1f} cm; declared grade is {c['grade']:+.1f} cm"))
                # Rule 3: measured grading monotonic, only where the spec itself grows
                # (a POM graded at 0, like a fixed inseam, is allowed to stay flat).
                spec_grows = p["spec"] is not None and c["spec"] is not None and c["spec"] > p["spec"]
                if spec_grows and p["measured"] is not None and c["measured"] is not None:
                    if c["measured"] <= p["measured"]:
                        out_drivers[cur.key].append(Driver(
                            "measured_grade_nonmonotonic", pom, cfg.nonmonotonic_points,
                            f"measured {c['measured']} cm is not larger than {prev.size} ({p['measured']} cm)"))


def _check_feedback(row, cfg, drivers, issues):
    if row.feedback_permission not in cfg.allowed_permissions:
        issues.append(DataIssue("feedback_permission", f"'{row.feedback_permission}': feedback excluded",
                                "feedback check"))
        return False
    n, s, l = row.feedback_n, row.feedback_too_small, row.feedback_too_large
    if n is None or s is None or l is None:
        issues.append(DataIssue("feedback_*", "missing feedback counts", "feedback check"))
        return False
    if min(n, s, l) < 0 or s + l > n:
        issues.append(DataIssue("feedback_*", f"inconsistent counts (too_small {s:g} + too_large {l:g} > n {n:g})",
                                "feedback check"))
        return False
    if n < cfg.feedback_min_n:
        issues.append(DataIssue("feedback_n", f"only {n:g} responses (< {cfg.feedback_min_n}); not scored",
                                "feedback check"))
        return False
    for direction, count in (("too small", s), ("too large", l)):
        share = count / n
        if share >= cfg.feedback_skew_share:
            drivers.append(Driver("feedback_skew", "overall", cfg.feedback_points,
                                  f"{count:g} of {n:g} permissioned responses ({share:.0%}) say {direction}"))
    return True


def _confidence(pom_evaluable, n_poms, issues, feedback_used):
    """Evidence-coverage label. Says how much of the input the rules could see,
    not how likely the flag is to be right."""
    if n_poms == 0:
        return "very low", "no measurement set is configured for this category"
    missing_poms = n_poms - pom_evaluable
    blocking = [i for i in issues if i.blocks not in INFO_ONLY]
    other = [i for i in blocking if i.blocks != "tolerance check"]
    if missing_poms == 0 and not blocking and feedback_used:
        return "higher", "all measurement checks and permissioned feedback were evaluable"
    if missing_poms == 0 and not blocking:
        return "medium", "all measurement checks evaluable; no usable feedback"
    if missing_poms == 0:
        return "low", f"measurement checks evaluable, but {len(other)} other input gap(s) block a rule"
    if missing_poms <= 1:
        return "low", (f"{missing_poms} point(s) of measure could not be checked"
                       + (f", plus {len(other)} other input gap(s)" if other else ""))
    return "very low", f"{missing_poms} points of measure could not be checked"


def assess(rows, cfg: BaselineConfig = DEFAULT_CONFIG):
    drivers = defaultdict(list)
    issues = defaultdict(list)
    by_style = defaultdict(list)
    for r in rows:
        by_style[r.style_id].append(r)
    _check_grading(by_style, cfg, drivers, issues)

    results = []
    for r in rows:
        d, iss = drivers[r.key], issues[r.key]
        poms = cfg.poms_for(r.category)
        if poms is None:
            iss.append(DataIssue("category", f"unknown category '{r.category}'; no measurement set configured",
                                 "all measurement checks"))
            poms = ()
        else:
            ignored = [p for p in r.pom if p not in poms
                       and any(v is not None for v in r.pom[p].values())]
            for p in ignored:
                iss.append(DataIssue(f"{p}_*", f"values present but '{p}' is not checked for {r.category}",
                                     "nothing (ignored)"))
        evaluable = sum(_check_pom(r, p, cfg, d, iss) for p in poms)
        fb_used = _check_feedback(r, cfg, d, iss)
        for name in cfg.extra_rules:
            for pom, pts, detail in run_rule(name, r, cfg):
                d.append(Driver(f"custom:{name}", pom, round(pts, 2), detail))
        score = round(sum(x.points for x in d), 2)
        conf, reason = _confidence(evaluable, len(poms), iss, fb_used)
        blocking = any(i.blocks not in INFO_ONLY for i in iss)
        if score >= cfg.flag_threshold:
            status = FLAG
        elif blocking:
            status = DATA
        elif score > 0:
            status = WATCH
        else:
            status = NONE
        results.append(Assessment(r.key, r.style_id, r.size, score, status, conf, reason,
                                  d, iss, fb_used, r.illustrative_label))
    results.sort(key=lambda a: (-a.score, a.key))
    return results
