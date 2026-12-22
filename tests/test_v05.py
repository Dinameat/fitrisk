"""v0.5: tech-pack importer, supplier comparison, brand plugin rules."""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from fitrisk import rules as rules_mod
from fitrisk.baseline import assess
from fitrisk.cli import main as cli_main
from fitrisk.config import DEFAULT_CONFIG
from fitrisk.config_io import ConfigError, fingerprint, load_config
from fitrisk.data import SchemaError, load_csv
from fitrisk.importers import ImportError_, import_sheets, write_rows
from fitrisk.suppliers import compare, load_samples

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic_fit_specs.csv"
TP = ROOT / "examples" / "techpack"
PLUGIN = ROOT / "examples" / "plugins" / "spec_lint.py"
LINT_CFG = ROOT / "examples" / "plugins" / "lint_config.json"


# --- importer -------------------------------------------------------------------

def test_import_roundtrip_through_baseline(tmp_path):
    rows, issues, poms = import_sheets(TP / "spec_sheet.csv", TP / "measured_sheet.csv", "FICTIONAL - test")
    assert poms == ["hip", "inseam", "waist"]
    assert len(rows) == 4
    out = tmp_path / "rows.csv"
    write_rows(rows, poms, out)
    results = {a.key: a for a in assess(load_csv(out))}
    assert results["SYN-PNT-04/L"].status == "flag_for_human_review"
    assert any(d.rule == "spec_grade_inconsistent" and d.pom == "hip" for d in results["SYN-PNT-04/XL"].drivers)


def test_unknown_pom_description_reported_not_guessed():
    _, issues, poms = import_sheets(TP / "spec_sheet.csv", TP / "measured_sheet.csv", "FICTIONAL - test")
    assert "knee" not in " ".join(poms)
    assert any("Knee width" in m for m in issues)


def test_grade_never_derived_from_spec_steps(tmp_path):
    sheet = tmp_path / "spec.csv"
    sheet.write_text("style_id,style_name,category,fit_intent,fabric_stretch_pct,pom_description,tol_cm,S,M\n"
                     "SYN-X,Fictional,bottom,regular,0,Inseam,1,80,85\n")
    rows, issues, _ = import_sheets(sheet, None, "FICTIONAL - test")
    assert rows[1]["inseam_grade_cm"] == ""
    assert any("no declared grade" in m for m in issues)


def test_source_note_required():
    with pytest.raises(ImportError_, match="source_note"):
        import_sheets(TP / "spec_sheet.csv", None, " ")


def test_size_columns_must_match(tmp_path):
    meas = tmp_path / "m.csv"
    meas.write_text("style_id,pom_description,S,M\nSYN-PNT-04,Inseam,81,81\n")
    with pytest.raises(ImportError_, match="size columns differ"):
        import_sheets(TP / "spec_sheet.csv", meas, "FICTIONAL - test")


def test_flat_graded_pom_not_flagged_nonmonotonic(tmp_path):
    rows, _, poms = import_sheets(TP / "spec_sheet.csv", TP / "measured_sheet.csv", "FICTIONAL - test")
    out = tmp_path / "rows.csv"
    write_rows(rows, poms, out)
    m = {a.key: a for a in assess(load_csv(out))}["SYN-PNT-04/M"]
    assert not any(d.rule == "measured_grade_nonmonotonic" and d.pom == "inseam" for d in m.drivers)


# --- suppliers --------------------------------------------------------------------

def test_supplier_bias_detected_and_small_samples_marked():
    findings, _ = compare(load_csv(DATA), load_samples(ROOT / "examples" / "suppliers" / "samples.csv"))
    by = {(f["supplier"], f["pom"]): f for f in findings}
    b = by[("Fictional Factory B", "chest")]
    assert b["follow_up"] and any(p.startswith("systematic bias") for p in b["patterns"])
    assert not by[("Fictional Factory A", "chest")]["follow_up"]
    assert any("too few" in p for p in by[("Fictional Factory C", "sleeve")]["patterns"])


def test_supplier_output_never_ranks():
    findings, _ = compare(load_csv(DATA), load_samples(ROOT / "examples" / "suppliers" / "samples.csv"))
    assert all(set(f) == {"supplier", "style_id", "pom", "n", "mean_dev_cm", "out_of_tol", "patterns", "follow_up"}
               for f in findings)


def test_supplier_duplicate_sample_rejected(tmp_path):
    p = tmp_path / "s.csv"
    p.write_text("style_id,size,pom,supplier,sample_id,measured_cm\n"
                 "SYN-TEE-01,M,chest,F,1,51\nSYN-TEE-01,M,chest,F,1,52\n")
    with pytest.raises(SchemaError, match="duplicate"):
        load_samples(p)


def test_missing_spec_is_noted_not_scored(tmp_path):
    p = tmp_path / "s.csv"
    p.write_text("style_id,size,pom,supplier,sample_id,measured_cm\nSYN-NOPE,M,chest,F,1,51\n")
    findings, notes = compare(load_csv(DATA), load_samples(p))
    assert findings == [] and notes


# --- plugins ------------------------------------------------------------------------

@pytest.fixture
def lint_loaded():
    rules_mod.load_plugin(PLUGIN)
    yield
    rules_mod._REGISTRY.pop("sizes_can_overlap", None)


def test_plugin_rule_adds_custom_drivers(lint_loaded):
    cfg = load_config(LINT_CFG)
    drivers = [d for a in assess(load_csv(DATA), cfg) for d in a.drivers if d.rule.startswith("custom:")]
    assert drivers and all("overlap" in d.detail for d in drivers)


def test_unregistered_rule_rejected():
    rules_mod._REGISTRY.pop("sizes_can_overlap", None)
    with pytest.raises(ConfigError, match="not registered"):
        load_config(LINT_CFG)


def test_rule_source_changes_fingerprint(lint_loaded):
    cfg = load_config(LINT_CFG)
    fp1 = fingerprint(cfg)

    def other(row, cfg):
        return []
    rules_mod._REGISTRY["sizes_can_overlap"] = other
    assert fingerprint(cfg) != fp1


def test_bad_rule_output_rejected():
    @rules_mod.register_rule("bad_points_test")
    def bad(row, cfg):
        return [("chest", 99, "too many points")]
    try:
        with pytest.raises(rules_mod.RuleError, match="points"):
            assess(load_csv(DATA), replace(DEFAULT_CONFIG, extra_rules=("bad_points_test",)))
    finally:
        rules_mod._REGISTRY.pop("bad_points_test", None)


def test_unexplained_finding_rejected():
    @rules_mod.register_rule("no_detail_test")
    def nod(row, cfg):
        return [("chest", 1, "  ")]
    try:
        with pytest.raises(rules_mod.RuleError, match="explain"):
            assess(load_csv(DATA), replace(DEFAULT_CONFIG, extra_rules=("no_detail_test",)))
    finally:
        rules_mod._REGISTRY.pop("no_detail_test", None)


def test_cli_with_plugin(tmp_path):
    out = tmp_path / "q.json"
    try:
        assert cli_main([str(DATA), "--plugin", str(PLUGIN), "--config", str(LINT_CFG), "--json", str(out)]) == 0
    finally:
        rules_mod._REGISTRY.pop("sizes_can_overlap", None)
    data = json.loads(out.read_text())
    assert any(d["rule"] == "custom:sizes_can_overlap" for r in data["results"] for d in r["drivers"])
