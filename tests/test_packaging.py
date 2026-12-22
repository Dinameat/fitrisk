"""Phase 1: packaging and quick-start commands run on the fictional examples."""
import importlib
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _scripts():
    return tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["scripts"]


def test_console_scripts_resolve_to_callables():
    for name, target in _scripts().items():
        mod, func = target.split(":")
        assert callable(getattr(importlib.import_module(mod), func)), name


def test_quickstart_commands_succeed(tmp_path):
    from fitrisk import cli, html_view, importers, review, suppliers
    data = str(ROOT / "data/synthetic_fit_specs.csv")
    ex = ROOT / "examples"
    assert cli.main([data, "--md", str(tmp_path / "q.md"), "--json", str(tmp_path / "q.json")]) == 0
    assert review.main(["status", "--queue", str(ex / "review_queue.json"),
                        "--log", str(ex / "example_decisions.jsonl")]) == 0
    assert html_view.main(["--queue", str(ex / "review_queue.json"),
                           "--log", str(ex / "example_decisions.jsonl"),
                           "--out", str(tmp_path / "q.html")]) == 0
    assert importers.main(["--spec", str(ex / "techpack/spec_sheet.csv"),
                           "--measured", str(ex / "techpack/measured_sheet.csv"),
                           "--source-note", "FICTIONAL - test", "--out", str(tmp_path / "rows.csv")]) == 0
    assert suppliers.main(["--rows", data, "--samples", str(ex / "suppliers/samples.csv"),
                           "--md", str(tmp_path / "s.md")]) == 0


def test_readme_makes_no_performance_claims():
    text = (ROOT / "README.md").read_text().lower()
    for phrase in ("reduces returns", "% accuracy", "improves fit", "validated probability"):
        assert phrase not in text
