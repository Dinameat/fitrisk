"""Usage: python -m fitrisk.cli data/synthetic_fit_specs.csv [--json out.json] [--md out.md]"""
import argparse
import json
import sys

from .baseline import assess
from .data import load_csv, SchemaError
from .report import to_markdown


def main(argv=None):
    ap = argparse.ArgumentParser(description="FitRisk synthetic-demo review queue")
    ap.add_argument("csv")
    ap.add_argument("--json")
    ap.add_argument("--md")
    args = ap.parse_args(argv)
    try:
        rows = load_csv(args.csv)
    except SchemaError as exc:
        print(f"Input rejected: {exc}", file=sys.stderr)
        return 2
    results = assess(rows)
    md = to_markdown(results)
    if args.md:
        open(args.md, "w").write(md)
    if args.json:
        json.dump([a.to_dict() for a in results], open(args.json, "w"), indent=2)
    if not (args.md or args.json):
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
