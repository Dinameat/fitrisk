"""Threshold sensitivity: which rows change status if a parameter moves.

This shows how fragile a flag is to the hand-picked parameters. It does not
say which setting is correct; that needs a real evaluation (roadmap Phase 6).
"""
from dataclasses import replace

from .baseline import assess

SENSITIVE_PARAMS = ("watch_ratio", "grade_abs_tol_cm", "feedback_min_n", "feedback_skew_share", "flag_threshold")


def _perturb(cfg, name, factor):
    v = getattr(cfg, name) * factor
    if name == "feedback_min_n":
        v = max(1, round(v))
    if name in ("watch_ratio", "feedback_skew_share"):
        v = min(v, 1.0)
    return replace(cfg, **{name: v})


def sensitivity(rows, cfg, step=0.10):
    base = {a.key: a.status for a in assess(rows, cfg)}
    changes = []
    for name in SENSITIVE_PARAMS:
        for factor in (1 - step, 1 + step):
            alt_cfg = _perturb(cfg, name, factor)
            for a in assess(rows, alt_cfg):
                if a.status != base[a.key]:
                    changes.append({
                        "param": name,
                        "from_value": getattr(cfg, name),
                        "to_value": getattr(alt_cfg, name),
                        "row": a.key,
                        "status_before": base[a.key],
                        "status_after": a.status,
                    })
    return changes


def to_markdown(changes, step=0.10) -> str:
    out = [f"## Sensitivity (each parameter moved ±{step:.0%}, one at a time)", ""]
    if not changes:
        out.append("No row changes status. That says the flags are stable to these moves, "
                   "not that the parameters are right.")
        return "\n".join(out)
    out += ["| Parameter | Value | Row | Status change |", "|---|---|---|---|"]
    for c in changes:
        out.append(f"| {c['param']} | {c['from_value']:g} → {c['to_value']:g} | {c['row']} | "
                   f"{c['status_before']} → {c['status_after']} |")
    out.append("\nRows listed here sit close to a hand-picked threshold; weigh them with extra care.")
    return "\n".join(out)
