"""Compare sample measurements from several suppliers (factories) against spec.

Looks for two transparent patterns per supplier, style and point of measure:
  * out of tolerance: how many samples fall outside the brand's tolerance
  * systematic bias: at least `min_samples` samples, ALL off in the same
    direction, with mean deviation >= `bias_share_of_tol` x tolerance

It ranks nothing and judges no supplier. It shows patterns for a person to
follow up. Small samples are reported as such.

Measurements file (long format, one row per measured sample):
  style_id, size, pom, supplier, sample_id, measured_cm
Spec comes from a FitRisk rows CSV (spec_cm and tol_cm per style/size/POM).

Usage:
  python -m fitrisk.suppliers --rows data.csv --samples samples.csv [--md out.md]
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from .data import SchemaError, load_csv

SAMPLE_COLUMNS = ["style_id", "size", "pom", "supplier", "sample_id", "measured_cm"]


def load_samples(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in SAMPLE_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise SchemaError(f"samples file missing columns: {missing}")
        out = []
        for i, r in enumerate(reader, 2):
            try:
                v = float(r["measured_cm"])
            except ValueError:
                raise SchemaError(f"samples line {i}: measured_cm not a number: {r['measured_cm']!r}")
            out.append({k: r[k].strip() for k in SAMPLE_COLUMNS[:-1]} | {"measured_cm": v, "line": i})
    seen = set()
    for s in out:
        k = (s["style_id"], s["size"], s["pom"], s["supplier"], s["sample_id"])
        if k in seen:
            raise SchemaError(f"samples line {s['line']}: duplicate sample {k}")
        seen.add(k)
    return out


def compare(rows, samples, min_samples=3, bias_share_of_tol=0.5):
    spec = {(r.style_id, r.size): r for r in rows}
    groups = defaultdict(list)
    notes = []
    for s in samples:
        row = spec.get((s["style_id"], s["size"]))
        if row is None or s["pom"] not in row.pom:
            notes.append(f"line {s['line']}: no spec for {s['style_id']}/{s['size']} {s['pom']}; skipped")
            continue
        p = row.pom[s["pom"]]
        if p["spec"] is None or p["tol"] is None or p["tol"] <= 0:
            notes.append(f"line {s['line']}: spec or tolerance missing for {s['style_id']}/{s['size']} {s['pom']}; skipped")
            continue
        dev = s["measured_cm"] - p["spec"]
        groups[(s["supplier"], s["style_id"], s["pom"])].append(
            {"size": s["size"], "dev": dev, "tol": p["tol"], "out": abs(dev) > p["tol"]})

    findings = []
    for (supplier, style, pom), items in sorted(groups.items()):
        devs = [i["dev"] for i in items]
        n = len(devs)
        mean = statistics.fmean(devs)
        tol = statistics.fmean(i["tol"] for i in items)
        out = sum(i["out"] for i in items)
        same_sign = all(d > 0 for d in devs) or all(d < 0 for d in devs)
        patterns = []
        if out:
            patterns.append(f"{out} of {n} samples outside tolerance")
        if n >= min_samples and same_sign and abs(mean) >= bias_share_of_tol * tol:
            direction = "large" if mean > 0 else "small"
            patterns.append(f"systematic bias: all {n} samples measure {direction}, mean {mean:+.2f} cm "
                            f"({abs(mean) / tol:.0%} of tolerance)")
        elif n < min_samples:
            patterns.append(f"only {n} sample(s); too few to judge bias")
        findings.append({"supplier": supplier, "style_id": style, "pom": pom, "n": n,
                         "mean_dev_cm": round(mean, 2), "out_of_tol": out, "patterns": patterns,
                         "follow_up": bool(out) or any(p.startswith("systematic") for p in patterns)})
    return findings, notes


def to_markdown(findings, notes):
    out = ["# Supplier measurement comparison (synthetic demo)", "",
           "> Patterns for a person to follow up. Not a supplier rating and not a decision.", "",
           "| Supplier | Style | POM | Samples | Mean deviation | Out of tol | Follow up? | Pattern |",
           "|---|---|---|---|---|---|---|---|"]
    for f in findings:
        out.append(f"| {f['supplier']} | {f['style_id']} | {f['pom']} | {f['n']} | {f['mean_dev_cm']:+g} cm | "
                   f"{f['out_of_tol']} | {'yes' if f['follow_up'] else 'no'} | {'; '.join(f['patterns']) or '-'} |")
    if notes:
        out += ["", "Notes:"] + [f"- {n}" for n in notes]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compare supplier sample measurements against spec")
    ap.add_argument("--rows", required=True)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--md")
    args = ap.parse_args(argv)
    try:
        findings, notes = compare(load_csv(args.rows), load_samples(args.samples))
    except SchemaError as exc:
        print(f"Input rejected: {exc}", file=sys.stderr)
        return 2
    md = to_markdown(findings, notes)
    if args.md:
        Path(args.md).write_text(md, encoding="utf-8")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
