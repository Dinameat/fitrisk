"""Loading and schema validation for FitRisk input rows."""
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .config import POINTS_OF_MEASURE

REQUIRED_COLUMNS = (
    ["style_id", "style_name", "category", "fit_intent", "size", "size_rank", "fabric_stretch_pct"]
    + [f"{p}_{k}" for p in POINTS_OF_MEASURE for k in ("spec_cm", "measured_cm", "tol_cm", "grade_cm")]
    + ["feedback_n", "feedback_too_small", "feedback_too_large", "feedback_permission",
       "illustrative_label", "source_note"]
)

PERMISSION_VALUES = {"yes", "no", "unknown"}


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


def parse_row(raw: dict, line_no: int) -> Row:
    try:
        poms = {
            p: {
                "spec": _num(raw[f"{p}_spec_cm"]),
                "measured": _num(raw[f"{p}_measured_cm"]),
                "tol": _num(raw[f"{p}_tol_cm"]),
                "grade": _num(raw[f"{p}_grade_cm"]),
            }
            for p in POINTS_OF_MEASURE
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
            pom=poms,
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
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise SchemaError(f"missing columns: {missing}")
        rows = [parse_row(r, i + 2) for i, r in enumerate(reader)]
    keys = [r.key for r in rows]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        raise SchemaError(f"duplicate style/size rows: {dupes}")
    return rows
