"""v0.2: category-specific points of measure.

Fixtures here are small, inline, FICTIONAL rows built only for these tests.
They are not part of the public demo dataset.
"""
import csv

import pytest

from fitrisk.baseline import assess, FLAG, DATA
from fitrisk.config import BaselineConfig
from fitrisk.data import load_csv, SchemaError

BASE = dict(style_name="Fictional", fit_intent="regular", fabric_stretch_pct="2",
            feedback_n="", feedback_too_small="", feedback_too_large="",
            feedback_permission="unknown", illustrative_label="none", source_note="FICTIONAL - test fixture")


def pom_cols(pom, spec="", measured="", tol="", grade=""):
    return {f"{pom}_spec_cm": spec, f"{pom}_measured_cm": measured,
            f"{pom}_tol_cm": tol, f"{pom}_grade_cm": grade}


def write(tmp_path, rows, name="in.csv"):
    fields = list(rows[0].keys())
    path = tmp_path / name
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return path


def row(style, category, size, rank, **poms):
    r = dict(style_id=style, category=category, size=size, size_rank=str(rank), **BASE)
    for name, vals in poms.items():
        r.update(pom_cols(name, *vals))
    return r


ALL_POMS = ("chest", "length", "sleeve", "waist", "hip", "inseam")


def full(style, category, size, rank, given):
    """Fill every POM column; blank for POMs not given."""
    poms = {p: given.get(p, ("", "", "", "")) for p in ALL_POMS}
    return row(style, category, size, rank, **poms)


def by_key(results):
    return {a.key: a for a in results}


def test_bottoms_checked_on_waist_hip_inseam(tmp_path):
    rows = [
        full("SYN-PNT-T1", "bottom", "30", 1, {"waist": ("76", "76.2", "1", ""), "hip": ("98", "98.1", "1", ""),
                                               "inseam": ("81", "81.0", "1", "")}),
        full("SYN-PNT-T1", "bottom", "32", 2, {"waist": ("81", "83.4", "1", "5"), "hip": ("103", "103.2", "1", "5"),
                                               "inseam": ("81", "81.1", "1", "0")}),
    ]
    a = by_key(assess(load_csv(write(tmp_path, rows))))["SYN-PNT-T1/32"]
    assert a.status == FLAG
    assert {d.pom for d in a.drivers} == {"waist"}
    assert a.confidence == "medium"  # all 3 bottom POMs evaluable, no permissioned feedback


def test_tops_do_not_require_bottom_poms(tmp_path):
    rows = [full("SYN-TOP-T2", "knit_top", "S", 1, {"chest": ("48", "48", "1", ""), "length": ("70", "70", "1", ""),
                                                    "sleeve": ("20", "20", "0.5", "")})]
    a = assess(load_csv(write(tmp_path, rows)))[0]
    assert not any(i.field.startswith(("waist", "hip", "inseam")) for i in a.data_issues)
    assert a.confidence == "medium"


def test_values_for_unchecked_pom_are_reported_not_scored(tmp_path):
    rows = [full("SYN-TOP-T3", "knit_top", "S", 1, {"chest": ("48", "48", "1", ""), "length": ("70", "70", "1", ""),
                                                    "sleeve": ("20", "20", "0.5", ""),
                                                    "inseam": ("81", "95", "1", "")})]
    a = assess(load_csv(write(tmp_path, rows)))[0]
    assert a.score == 0
    assert any(i.field == "inseam_*" and i.blocks == "nothing (ignored)" for i in a.data_issues)
    assert a.status != DATA


def test_unknown_category_is_data_issue(tmp_path):
    rows = [full("SYN-ODD-T4", "swimwear", "S", 1, {"chest": ("48", "60", "1", "")})]
    a = assess(load_csv(write(tmp_path, rows)))[0]
    assert a.status == DATA
    assert a.confidence == "very low"
    assert a.drivers == []


def test_category_pom_missing_from_file(tmp_path):
    # A dress needs chest, waist, length. This file only declares chest and length.
    r = row("SYN-DRS-T5", "dress", "S", 1, chest=("46", "46", "1", ""), length=("100", "100", "1", ""))
    a = assess(load_csv(write(tmp_path, [r])))[0]
    assert any(i.field == "waist_*" for i in a.data_issues)
    assert a.confidence == "low"


def test_mixed_category_style_is_flagged_as_data_issue(tmp_path):
    rows = [
        full("SYN-MIX-T6", "knit_top", "S", 1, {"chest": ("48", "48", "1", "")}),
        full("SYN-MIX-T6", "woven_top", "M", 2, {"chest": ("51", "51", "1", "3")}),
    ]
    results = assess(load_csv(write(tmp_path, rows)))
    assert all(any("mixed categories" in i.issue for i in a.data_issues) for a in results)


def test_incomplete_pom_column_group_rejected(tmp_path):
    r = row("SYN-BAD-T7", "knit_top", "S", 1, chest=("48", "48", "1", ""))
    del r["chest_grade_cm"]
    with pytest.raises(SchemaError, match="chest_grade_cm"):
        load_csv(write(tmp_path, [r]))


def test_brand_can_override_category_sets(tmp_path):
    rows = [full("SYN-TOP-T8", "knit_top", "S", 1, {"chest": ("48", "48", "1", "")})]
    cfg = BaselineConfig(category_poms={"knit_top": ("chest",)})
    a = assess(load_csv(write(tmp_path, rows)), cfg)[0]
    assert a.confidence == "medium"
