import copy
from pathlib import Path

import pytest

from fitrisk.baseline import assess, FLAG, DATA, WATCH, NONE
from fitrisk.config import BaselineConfig
from fitrisk.data import load_csv, SchemaError

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "synthetic_fit_specs.csv"


@pytest.fixture
def rows():
    return load_csv(DATA_PATH)


def by_key(results):
    return {a.key: a for a in results}


def rules(a):
    return {d.rule for d in a.drivers}


# --- dataset guardrails -------------------------------------------------------

def test_dataset_is_twelve_fictional_rows(rows):
    assert len(rows) == 12
    assert all(r.source_note.startswith("FICTIONAL") for r in rows)
    assert all(r.style_id.startswith("SYN-") for r in rows)


def test_missing_column_rejected(tmp_path):
    text = DATA_PATH.read_text().splitlines()
    header = text[0].replace("chest_tol_cm,", "")
    bad = tmp_path / "bad.csv"
    bad.write_text("\n".join([header] + text[1:2]))
    with pytest.raises(SchemaError, match="missing columns"):
        load_csv(bad)


def test_bad_permission_value_rejected(tmp_path):
    text = DATA_PATH.read_text().replace(",yes,no_concern", ",maybe,no_concern", 1)
    bad = tmp_path / "bad.csv"
    bad.write_text(text)
    with pytest.raises(SchemaError, match="feedback_permission"):
        load_csv(bad)


# --- rule behaviour on the synthetic rows ------------------------------------

def test_out_of_tolerance_flags(rows):
    a = by_key(assess(rows))["SYN-TEE-01/L"]
    assert a.status == FLAG
    assert "out_of_tolerance" in rules(a)


def test_spec_grade_inconsistency_detected(rows):
    a = by_key(assess(rows))["SYN-OVR-02/L"]
    assert "spec_grade_inconsistent" in rules(a)


def test_nonmonotonic_measured_grade_detected(rows):
    a = by_key(assess(rows))["SYN-SWT-03/L"]
    assert "measured_grade_nonmonotonic" in rules(a)


def test_missing_measurement_reported_not_guessed(rows):
    a = by_key(assess(rows))["SYN-OVR-02/L"]
    assert any(i.field == "sleeve_measured" for i in a.data_issues)
    assert a.confidence in ("low", "very low")
    assert not any(d.pom == "sleeve" and d.rule == "out_of_tolerance" for d in a.drivers)


def test_missing_tolerance_gives_data_status(rows):
    a = by_key(assess(rows))["SYN-SWT-03/M"]
    assert a.status == DATA


def test_unpermissioned_feedback_is_never_used(rows):
    for a in assess(rows):
        if a.style_id == "SYN-OVR-02":
            assert a.feedback_used is False
            assert "feedback_skew" not in rules(a)


def test_inconsistent_feedback_counts_excluded(rows):
    a = by_key(assess(rows))["SYN-SWT-03/XL"]
    assert a.feedback_used is False
    assert any("inconsistent counts" in i.issue for i in a.data_issues)


def test_small_feedback_sample_not_scored(rows):
    a = by_key(assess(rows))["SYN-TEE-01/XL"]
    assert a.feedback_used is False


def test_feedback_alone_is_below_threshold(rows):
    a = by_key(assess(rows))["SYN-SWT-03/S"]
    assert a.status == WATCH


def test_no_status_implies_approval(rows):
    statuses = {a.status for a in assess(rows)}
    assert statuses <= {FLAG, DATA, WATCH, NONE}
    assert not any("approv" in s or "pass" in s for s in statuses)


def test_every_flag_has_drivers(rows):
    for a in assess(rows):
        if a.status in (FLAG, WATCH):
            assert a.drivers
        assert a.to_dict()["score_meaning"].endswith("not a probability")


def test_deterministic(rows):
    assert [x.to_dict() for x in assess(rows)] == [x.to_dict() for x in assess(copy.deepcopy(rows))]


def test_threshold_is_configurable(rows):
    strict = BaselineConfig(flag_threshold=100)
    assert all(a.status != FLAG for a in assess(rows, strict))
