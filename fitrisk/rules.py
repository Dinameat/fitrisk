"""Brand-specific extra rules ("plugins").

A rule is a plain Python function `rule(row, cfg) -> list of (pom, points, detail)`.
Register it with @register_rule("name"), then switch it on by listing the name
in the config's `extra_rules`. Its findings appear as drivers named
`custom:<name>`, with the same transparency as the built-in rules.

SECURITY: loading a plugin file runs its Python code. Only load files you wrote
or reviewed. Plugin source is included in the config fingerprint, so a changed
rule changes the fingerprint.
"""
import importlib.util
import inspect
from pathlib import Path

MAX_POINTS = 5.0
_REGISTRY = {}


class RuleError(ValueError):
    pass


def register_rule(name):
    if not name or not name.replace("_", "").isalnum():
        raise RuleError(f"rule name must be letters, digits and underscores: {name!r}")

    def deco(fn):
        if name in _REGISTRY and _REGISTRY[name] is not fn:
            raise RuleError(f"rule {name!r} is already registered")
        _REGISTRY[name] = fn
        return fn
    return deco


def get_rule(name):
    if name not in _REGISTRY:
        raise RuleError(f"extra rule {name!r} is not registered (load its plugin file first)")
    return _REGISTRY[name]


def registered():
    return sorted(_REGISTRY)


def rule_source(name):
    try:
        return inspect.getsource(get_rule(name))
    except (OSError, TypeError):
        return name


def load_plugin(path):
    path = Path(path)
    if not path.is_file():
        raise RuleError(f"plugin file not found: {path}")
    spec = importlib.util.spec_from_file_location(f"fitrisk_plugin_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_rule(name, row, cfg):
    """Run one extra rule and validate what it returns."""
    out = get_rule(name)(row, cfg) or []
    checked = []
    for item in out:
        if not (isinstance(item, tuple) and len(item) == 3):
            raise RuleError(f"rule {name!r} must return (pom, points, detail) tuples")
        pom, points, detail = item
        if isinstance(points, bool) or not isinstance(points, (int, float)) or not 0 <= points <= MAX_POINTS:
            raise RuleError(f"rule {name!r} returned points={points!r}; must be 0-{MAX_POINTS:g}")
        if not str(detail).strip():
            raise RuleError(f"rule {name!r} must explain every finding (empty detail)")
        checked.append((str(pom), float(points), str(detail)))
    return checked
