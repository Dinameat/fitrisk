"""Import a tech-pack style spec sheet into FitRisk rows.

Many tech packs lay out a size chart as one row per point of measure (POM) and
one column per size. This module reads that GENERIC layout. It is not an
adapter for any specific CAD or PLM product; those need real sample exports
before an adapter can be written and tested.

Spec sheet columns:
  style_id, style_name, category, fit_intent, fabric_stretch_pct,
  pom_description, tol_cm, [grade_cm], <size columns in order, e.g. S, M, L, XL>
  grade_cm (optional) is the brand's declared grade increment per size for that
  POM. Without it, FitRisk cannot check grading and says so.
Measured sheet columns:
  style_id, pom_description, <the same size columns>

POM descriptions are mapped to FitRisk POM names through an alias table.
Unknown descriptions are reported and skipped, never guessed.

Usage:
  python -m fitrisk.importers --spec spec.csv --measured measured.csv \\
      --source-note "FICTIONAL - example" --out rows.csv
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

from .data import BASE_COLUMNS, POM_SUFFIXES

SPEC_FIXED = ["style_id", "style_name", "category", "fit_intent", "fabric_stretch_pct", "pom_description", "tol_cm"]
MEAS_FIXED = ["style_id", "pom_description"]

DEFAULT_ALIASES = {
    "chest": ["chest", "1/2 chest", "chest width", "half chest", "chest 1/2", "bust", "1/2 bust"],
    "length": ["length", "body length", "front length", "hps length", "cb length", "center back length"],
    "sleeve": ["sleeve", "sleeve length", "sleeve length from shoulder", "sleeve from cb"],
    "waist": ["waist", "1/2 waist", "waist width", "waist relaxed"],
    "hip": ["hip", "1/2 hip", "hip width", "seat"],
    "inseam": ["inseam", "inside leg", "inside leg length"],
}


class ImportError_(ValueError):
    pass


def _norm(text):
    return " ".join((text or "").strip().lower().replace("½", "1/2").split())


def build_alias_index(aliases):
    index = {}
    for pom, names in aliases.items():
        for n in names:
            key = _norm(n)
            if key in index and index[key] != pom:
                raise ImportError_(f"alias {n!r} maps to both {index[key]} and {pom}")
            index[key] = pom
    return index


def _num(v, where):
    v = (v or "").strip()
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        raise ImportError_(f"{where}: not a number: {v!r}")


def _read(path, fixed):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        cols = reader.fieldnames or []
        missing = [c for c in fixed if c not in cols]
        if missing:
            raise ImportError_(f"{Path(path).name}: missing columns {missing}")
        sizes = [c for c in cols if c not in fixed and c != "grade_cm"]
        if not sizes:
            raise ImportError_(f"{Path(path).name}: no size columns found")
        return list(reader), sizes


def import_sheets(spec_path, measured_path, source_note, aliases=None):
    """Return (rows, issues). rows are dicts in FitRisk CSV schema."""
    if not (source_note or "").strip():
        raise ImportError_("source_note is required (say where the data came from)")
    index = build_alias_index(aliases or DEFAULT_ALIASES)
    issues = []

    spec_rows, sizes = _read(spec_path, SPEC_FIXED)
    meas_rows, meas_sizes = _read(measured_path, MEAS_FIXED) if measured_path else ([], sizes)
    if meas_sizes != sizes:
        raise ImportError_(f"size columns differ: spec {sizes} vs measured {meas_sizes}")

    styles = {}
    spec = defaultdict(dict)   # style -> pom -> {"tol":, "by_size": {}}
    for i, r in enumerate(spec_rows, 2):
        sid = r["style_id"].strip()
        pom = index.get(_norm(r["pom_description"]))
        if pom is None:
            issues.append(f"spec line {i}: POM '{r['pom_description']}' has no alias; skipped")
            continue
        if pom in spec[sid]:
            raise ImportError_(f"spec line {i}: {sid} has '{pom}' twice")
        meta = {k: r[k].strip() for k in ("style_name", "category", "fit_intent", "fabric_stretch_pct")}
        if sid in styles and styles[sid] != meta:
            raise ImportError_(f"spec line {i}: style {sid} has inconsistent style details")
        styles[sid] = meta
        spec[sid][pom] = {"tol": _num(r["tol_cm"], f"spec line {i} tol_cm"),
                          "grade": _num(r.get("grade_cm"), f"spec line {i} grade_cm"),
                          "by_size": {s: _num(r[s], f"spec line {i} size {s}") for s in sizes}}

    measured = defaultdict(dict)
    for i, r in enumerate(meas_rows, 2):
        sid = r["style_id"].strip()
        pom = index.get(_norm(r["pom_description"]))
        if pom is None:
            issues.append(f"measured line {i}: POM '{r['pom_description']}' has no alias; skipped")
            continue
        if sid not in spec:
            issues.append(f"measured line {i}: style {sid} not in spec sheet; skipped")
            continue
        measured[sid][pom] = {s: _num(r[s], f"measured line {i} size {s}") for s in sizes}

    all_poms = sorted({p for d in spec.values() for p in d})
    rows = []
    for sid, poms in spec.items():
        for rank, size in enumerate(sizes, 1):
            row = {"style_id": sid, **styles[sid], "size": size, "size_rank": str(rank),
                   "feedback_n": "", "feedback_too_small": "", "feedback_too_large": "",
                   "feedback_permission": "unknown", "illustrative_label": "",
                   "source_note": source_note.strip()}
            for pom in all_poms:
                p = poms.get(pom)
                spec_v = p["by_size"][size] if p else None
                meas_v = measured.get(sid, {}).get(pom, {}).get(size) if p else None
                row[f"{pom}_spec_cm"] = "" if spec_v is None else f"{spec_v:g}"
                row[f"{pom}_measured_cm"] = "" if meas_v is None else f"{meas_v:g}"
                row[f"{pom}_tol_cm"] = "" if not p or p["tol"] is None else f"{p['tol']:g}"
                # Declared grade comes ONLY from the sheet's grade_cm column, never derived from
                # the spec steps themselves (that would make the grading check meaningless).
                grade = p["grade"] if p and rank > 1 else None
                row[f"{pom}_grade_cm"] = "" if grade is None else f"{grade:g}"
            rows.append(row)
    for sid, poms in spec.items():
        no_grade = sorted(p for p, v in poms.items() if v["grade"] is None)
        if no_grade:
            issues.append(f"style {sid}: no declared grade for {no_grade}; grading check will report missing data")
    for sid in spec:
        if sid not in measured:
            issues.append(f"style {sid}: no measured values found; tolerance checks will report missing data")
    return rows, issues, all_poms


def write_rows(rows, poms, out_path):
    fields = BASE_COLUMNS[:7] + [f"{p}_{s}" for p in poms for s in POM_SUFFIXES] + BASE_COLUMNS[7:]
    with Path(out_path).open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Import a generic tech-pack size chart into FitRisk rows")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--measured")
    ap.add_argument("--source-note", required=True)
    ap.add_argument("--aliases", help="JSON {pom: [descriptions...]} replacing the defaults")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        aliases = json.loads(Path(args.aliases).read_text()) if args.aliases else None
        rows, issues, poms = import_sheets(args.spec, args.measured, args.source_note, aliases)
    except ImportError_ as exc:
        print(f"Import rejected: {exc}", file=sys.stderr)
        return 2
    write_rows(rows, poms, args.out)
    print(f"Wrote {len(rows)} rows ({len(poms)} POMs) to {args.out}")
    for msg in issues:
        print(f"  note: {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
