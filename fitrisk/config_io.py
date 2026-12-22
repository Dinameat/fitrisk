"""Per-brand configuration files (JSON) and reproducibility fingerprints.

A config file may set any BaselineConfig field. Unknown keys, wrong types and
out-of-range values are rejected; nothing is silently ignored.
"""
import hashlib
import json
from dataclasses import asdict, fields, replace
from pathlib import Path

from .config import DEFAULT_CONFIG, BaselineConfig
from .rules import RuleError, get_rule, rule_source


class ConfigError(ValueError):
    pass


_NUMERIC_RANGES = {
    "watch_ratio": (0, 1),
    "watch_points": (0, 10),
    "out_of_tol_base_points": (0, 10),
    "out_of_tol_extra_cap": (0, 10),
    "grade_abs_tol_cm": (0, 10),
    "grade_points": (0, 10),
    "nonmonotonic_points": (0, 10),
    "feedback_min_n": (1, 100000),
    "feedback_skew_share": (0, 1),
    "feedback_points": (0, 10),
    "flag_threshold": (0, 100),
    "stretch_tol_factor": (0, 10),
    "stretch_cap_pct": (0, 100),
}


def _validate(cfg: BaselineConfig):
    for name, (lo, hi) in _NUMERIC_RANGES.items():
        v = getattr(cfg, name)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ConfigError(f"{name} must be a number")
        if not lo <= v <= hi:
            raise ConfigError(f"{name}={v} outside allowed range [{lo}, {hi}]")
    if not isinstance(cfg.adjustments_enabled, bool):
        raise ConfigError("adjustments_enabled must be true or false")
    if not isinstance(cfg.category_poms, dict) or not cfg.category_poms:
        raise ConfigError("category_poms must be a non-empty object")
    for cat, poms in cfg.category_poms.items():
        if not poms or not all(isinstance(p, str) and p.isidentifier() for p in poms):
            raise ConfigError(f"category_poms[{cat!r}] must be a non-empty list of measurement names")
    for intent, m in cfg.fit_intent_tol_multiplier.items():
        if isinstance(m, bool) or not isinstance(m, (int, float)) or not 0.5 <= m <= 2:
            raise ConfigError(f"fit_intent_tol_multiplier[{intent!r}] must be between 0.5 and 2")
    for name in cfg.extra_rules:
        try:
            get_rule(name)
        except RuleError as exc:
            raise ConfigError(str(exc)) from exc
    if set(cfg.allowed_permissions) - {"yes"}:
        raise ConfigError("allowed_permissions may only contain 'yes': unpermissioned feedback is never used")
    return cfg


def load_config(path) -> BaselineConfig:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("config must be a JSON object")
    data = {k: v for k, v in data.items() if not k.startswith("_")}  # "_comment" keys allowed
    known = {f.name for f in fields(BaselineConfig)}
    unknown = sorted(set(data) - known)
    if unknown:
        raise ConfigError(f"unknown config keys: {unknown}")
    for key in ("category_poms",):
        if key in data and isinstance(data[key], dict):
            data[key] = {k: tuple(v) for k, v in data[key].items()}
    for key in ("stretch_poms", "allowed_permissions", "extra_rules"):
        if key in data and isinstance(data[key], list):
            data[key] = tuple(data[key])
    return _validate(replace(DEFAULT_CONFIG, **data))


def fingerprint(cfg: BaselineConfig) -> str:
    """Short, stable hash of every parameter. Same fingerprint = same rules."""
    payload = asdict(cfg)
    payload["_extra_rule_sources"] = {n: rule_source(n) for n in cfg.extra_rules}
    canon = json.dumps(payload, sort_keys=True, default=list)
    return hashlib.sha256(canon.encode()).hexdigest()[:12]
