"""Human-readable review queue."""
from .baseline import FLAG, DATA, WATCH, NONE

HEADER = """# FitRisk review queue (synthetic demo)

> All rows are FICTIONAL. Scores are review-priority points from transparent rules,
> not probabilities, and nothing here is an approval. A person decides every row.

"""

STATUS_TEXT = {
    FLAG: "Flag for human review",
    DATA: "Inputs incomplete: review the data",
    WATCH: "Signals below flag threshold",
    NONE: "No rule triggered (not an approval)",
}


def to_markdown(results, config_fingerprint=None, adjustments_enabled=False) -> str:
    out = [HEADER]
    if config_fingerprint:
        out.append(f"Config fingerprint `{config_fingerprint}`; tolerance adjustments "
                   f"{'ON (stretch and fit intent; shown in each driver)' if adjustments_enabled else 'off'}.\n")
    out += ["| Row | Status | Score | Evidence coverage |", "|---|---|---|---|"]
    for a in results:
        out.append(f"| {a.key} | {STATUS_TEXT[a.status]} | {a.score:g} | {a.confidence} |")
    out.append("")
    for a in results:
        out.append(f"## {a.key}: {STATUS_TEXT[a.status]}")
        out.append(f"Score {a.score:g} (points, not a probability). Evidence coverage: **{a.confidence}**, "
                   f"{a.confidence_reason}.")
        if a.drivers:
            out.append("\nDrivers:")
            out += [f"- `{d.rule}` [{d.pom}] +{d.points:g}: {d.detail}" for d in a.drivers]
        else:
            out.append("\nDrivers: none triggered with the data provided.")
        if a.data_issues:
            out.append("\nMissing or inconsistent data:")
            out += [f"- {i.field}: {i.issue} (blocks {i.blocks})" for i in a.data_issues]
        out.append(f"\nIllustrative label (not expert-validated): {a.illustrative_label}\n")
    return "\n".join(out)
