"""Loading and schema validation for FitRisk input rows.

v0.2: points of measure are discovered from the header. Any column named
`{pom}_spec_cm` declares a POM, and that POM must then also have
`{pom}_measured_cm`, `{pom}_tol_cm` and `{pom}_grade_cm`. Which POMs a row is
checked on is decided by its category (see config.CATEGORY_POMS).
"""
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

BASE_COLUMNS = [
    "style_id", "style_name", "category", "fit_intent", "size", "size_rank", "fabric_stretch_pct",
    "feedback_n", "feedback_too_small", "feedback_too_large", "feedback_permission",
    "illustrative_label", "source_note",
]
POM_SUFFIXES = ("spec_cm", "measured_cm", "tol_cm", "grade_cm")
PERMISSION_VALUES = {"yes", "no", "unknown"}
_POM_RE = re.compile(r"^([a-z][a-z0-9]*)_spec_cm$")


class SchemaError(ValueError):
    pass


def _num(value: str) -> Optional[float]:
    value = (value or "").strip()
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        raise SchemaError(f"not a number: {value!r}")


@dataclass
class Row:
    style_id: str
    style_name: str
    category: str
    fit_intent: str
    size: str
    size_rank: int
    fabric_stretch_pct: Optional[float]
    pom: dict            # pom -> {"spec":, "measured":, "tol":, "grade":}
    feedback_n: Optional[float]
    feedback_too_small: Optional[float]
    feedback_too_large: Optional[float]
    feedback_permission: str
    illustrative_label: str
    source_note: str

    @property
    def key(self):
        return f"{self.style_id}/{self.size}"


def discover_poms(fieldnames) -> tuple:
    poms = tuple(m.group(1) for f in fieldnames for m in [_POM_RE.match(f)] if m)
    if not poms:
        raise SchemaError("no point-of-measure columns (expected e.g. chest_spec_cm)")
    return poms


def required_columns(poms) -> list:
    return BASE_COLUMNS + [f"{p}_{s}" for p in poms for s in POM_SUFFIXES]


def parse_row(raw: dict, line_no: int, poms) -> Row:
    try:
        pom_values = {
            p: {
                "spec": _num(raw[f"{p}_spec_cm"]),
                "measured": _num(raw[f"{p}_measured_cm"]),
                "tol": _num(raw[f"{p}_tol_cm"]),
                "grade": _num(raw[f"{p}_grade_cm"]),
            }
            for p in poms
        }
        perm = (raw["feedback_permission"] or "unknown").strip().lower()
        if perm not in PERMISSION_VALUES:
            raise SchemaError(f"feedback_permission must be one of {sorted(PERMISSION_VALUES)}")
        return Row(
            style_id=raw["style_id"].strip(),
            style_name=raw["style_name"].strip(),
            category=raw["category"].strip(),
            fit_intent=raw["fit_intent"].strip(),
            size=raw["size"].strip(),
            size_rank=int(raw["size_rank"]),
            fabric_stretch_pct=_num(raw["fabric_stretch_pct"]),
            pom=pom_values,
            feedback_n=_num(raw["feedback_n"]),
            feedback_too_small=_num(raw["feedback_too_small"]),
            feedback_too_large=_num(raw["feedback_too_large"]),
            feedback_permission=perm,
            illustrative_label=raw["illustrative_label"].strip(),
            source_note=raw["source_note"].strip(),
        )
    except (SchemaError, ValueError) as exc:
        raise SchemaError(f"line {line_no}: {exc}") from exc


def load_csv(path) -> list:
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames or []
        poms = discover_poms(fieldnames)
        missing = [c for c in required_columns(poms) if c not in fieldnames]
        if missing:
            raise SchemaError(f"missing columns: {missing}")
        rows = [parse_row(r, i + 2, poms) for i, r in enumerate(reader)]
    keys = [r.key for r in rows]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        raise SchemaError(f"duplicate style/size rows: {dupes}")
    return rows
