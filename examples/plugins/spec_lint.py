"""Example brand plugin: a spec-sheet lint rule (FICTIONAL threshold).

Load with:  python -m fitrisk.cli data.csv --plugin examples/plugins/spec_lint.py \
                --config examples/plugins/lint_config.json
"""
from fitrisk.rules import register_rule


@register_rule("sizes_can_overlap")
def sizes_can_overlap(row, cfg):
    """If the tolerance band (±tol) is as wide as the grade step, a sample of one size can
    legally measure like the next size. That is a spec-sheet issue worth a human look."""
    findings = []
    for pom, v in row.pom.items():
        tol, grade = v["tol"], v["grade"]
        if tol and grade and grade > 0 and 2 * tol >= grade:
            findings.append((pom, 0.5, f"tolerance band ±{tol:g} cm ({2 * tol:g} cm wide) is at least the "
                                       f"{grade:g} cm grade step, so neighbouring sizes can overlap"))
    return findings
