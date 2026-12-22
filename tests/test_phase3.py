"""v0.3: optional adjustments, brand config files, fingerprints, sensitivity."""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from fitrisk.baseline import assess
from fitrisk.cli import main
from fitrisk.config import DEFAULT_CONFIG
from fitrisk.config_io import ConfigError, fingerprint, load_config
from fitrisk.data import load_csv
from fitrisk.sensitivity import sensitivity

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "synthetic_fit_specs.csv"
EXAMPLE_CFG = ROOT / "examples" / "brand_config.example.json"
ON = replace(DEFAULT_CONFIG, adjustments_enabled=True)


@pytest.fixture
def rows():
    return load_csv(DATA_PATH)


def by_key(results):
    return {a.key: a for a in results}


def write_cfg(tmp_path, data):
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(data))
    return p


# --- adjustments ---------------------------------------------------------------

def test_adjustments_off_by_default_change_nothing(rows):
    assert DEFAULT_CONFIG.adjustments_enabled is False
    for a in assess(rows):
        assert all("adjusted" not in d.detail for d in a.drivers)


def test_stretch_widens_circumference_tolerance_only(rows):
    tee_l = by_key(assess(rows, ON))["SYN-TEE-01/L"]
    chest = next(d for d in tee_l.drivers if d.pom == "chest")
    assert "stretch 5%" in chest.detail and "adjusted tolerance" in chest.detail
    base_chest = next(d for d in by_key(assess(rows))["SYN-TEE-01/L"].drivers if d.pom == "chest")
    assert chest.points < base_chest.points  # more tolerance -> fewer points, never hidden


def test_stretch_not_applied_to_length(rows):
    ovr_xl = by_key(assess(rows, ON))["SYN-OVR-02/XL"]
    length = next(d for d in ovr_xl.drivers if d.pom == "length")
    assert "stretch" not in length.detail
    assert "relaxed fit x1.1" in length.detail


def test_slim_fit_tightens_tolerance(rows):
    swt_l = by_key(assess(rows, ON))["SYN-SWT-03/L"]
    length = next(d for d in swt_l.drivers if d.rule == "out_of_tolerance")
    assert "slim fit x0.9" in length.detail


def test_stretch_is_capped(rows):
    r = rows[0]
    r.fabric_stretch_pct = 80
    cfg = replace(ON, stretch_cap_pct=20, stretch_tol_factor=2.0)
    from fitrisk.baseline import effective_tolerance
    tol, note = effective_tolerance(r, "chest", 1.0, cfg, [])
    assert tol == pytest.approx(1.4)
    assert "stretch 80%" in note


def test_unknown_fit_intent_reported_not_guessed(rows):
    rows[0].fit_intent = "oversized"
    a = by_key(assess(rows, ON))[rows[0].key]
    assert any(i.field == "fit_intent" and i.blocks == "adjustment" for i in a.data_issues)


def test_missing_stretch_reported_once(rows):
    rows[0].fabric_stretch_pct = None
    a = by_key(assess(rows, ON))[rows[0].key]
    assert sum(i.field == "fabric_stretch_pct" for i in a.data_issues) == 1


# --- config files ----------------------------------------------------------------

def test_example_config_loads(rows):
    cfg = load_config(EXAMPLE_CFG)
    assert cfg.adjustments_enabled is True
    assert assess(rows, cfg)


def test_unknown_key_rejected(tmp_path):
    with pytest.raises(ConfigError, match="unknown config keys"):
        load_config(write_cfg(tmp_path, {"flag_treshold": 3}))


def test_out_of_range_rejected(tmp_path):
    with pytest.raises(ConfigError, match="outside allowed range"):
        load_config(write_cfg(tmp_path, {"feedback_skew_share": 1.5}))


def test_wrong_type_rejected(tmp_path):
    with pytest.raises(ConfigError, match="must be a number"):
        load_config(write_cfg(tmp_path, {"flag_threshold": "high"}))


def test_config_cannot_enable_unpermissioned_feedback(tmp_path):
    with pytest.raises(ConfigError, match="never used"):
        load_config(write_cfg(tmp_path, {"allowed_permissions": ["yes", "unknown"]}))


# --- fingerprint -------------------------------------------------------------------

def test_fingerprint_stable_and_sensitive():
    assert fingerprint(DEFAULT_CONFIG) == fingerprint(replace(DEFAULT_CONFIG))
    assert fingerprint(DEFAULT_CONFIG) != fingerprint(replace(DEFAULT_CONFIG, flag_threshold=2.1))


def test_report_shows_fingerprint(tmp_path):
    out = tmp_path / "q.md"
    assert main([str(DATA_PATH), "--md", str(out)]) == 0
    assert fingerprint(DEFAULT_CONFIG) in out.read_text()


# --- sensitivity ---------------------------------------------------------------------

def test_sensitivity_lists_only_status_changes(rows):
    changes = sensitivity(rows, DEFAULT_CONFIG)
    assert all(c["status_before"] != c["status_after"] for c in changes)
    assert any(c["row"] == "SYN-SWT-03/S" and c["param"] == "feedback_min_n" for c in changes)


def test_cli_rejects_bad_config(tmp_path, capsys):
    assert main([str(DATA_PATH), "--config", str(write_cfg(tmp_path, {"nope": 1}))]) == 2
    assert "Input rejected" in capsys.readouterr().err
