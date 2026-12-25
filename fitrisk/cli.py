"""Usage:
  python -m fitrisk.cli data/synthetic_fit_specs.csv [--config brand.json]
         [--sensitivity] [--json out.json] [--md out.md]
Author: Dina Torabi (https://github.com/Dinameat)
Copyright (c) 2026 Dina Torabi. Licensed under GPL-3.0-or-later (see LICENSE).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from .baseline import assess
from .config import DEFAULT_CONFIG
from .config_io import ConfigError, fingerprint, load_config
from .data import SchemaError, load_csv
from .report import to_markdown
from .rules import RuleError, load_plugin
from .sensitivity import sensitivity, to_markdown as sens_markdown


def main(argv=None):
    ap = argparse.ArgumentParser(description="FitRisk synthetic-demo review queue")
    ap.add_argument("csv")
    ap.add_argument("--config", help="per-brand JSON config (see examples/brand_config.example.json)")
    ap.add_argument("--plugin", action="append", default=[],
                    help="Python file registering extra rules (runs its code; only load files you trust)")
    ap.add_argument("--sensitivity", action="store_true", help="add a ±10%% threshold sensitivity section")
    ap.add_argument("--json")
    ap.add_argument("--md")
    args = ap.parse_args(argv)
    try:
        for plugin in args.plugin:
            load_plugin(plugin)
        cfg = load_config(args.config) if args.config else DEFAULT_CONFIG
        rows = load_csv(args.csv)
    except (SchemaError, ConfigError, RuleError) as exc:
        print(f"Input rejected: {exc}", file=sys.stderr)
        return 2
    results = assess(rows, cfg)
    fp = fingerprint(cfg)
    md = to_markdown(results, fp, cfg.adjustments_enabled)
    changes = sensitivity(rows, cfg) if args.sensitivity else None
    if changes is not None:
        md += "\n\n" + sens_markdown(changes)
    if args.md:
        open(args.md, "w").write(md)
    if args.json:
        payload = {"config_fingerprint": fp, "adjustments_enabled": cfg.adjustments_enabled,
                   "input_file": Path(args.csv).name,
                   "input_sha256": hashlib.sha256(Path(args.csv).read_bytes()).hexdigest()[:12],
                   "results": [a.to_dict() for a in results]}
        if changes is not None:
            payload["sensitivity"] = changes
        json.dump(payload, open(args.json, "w"), indent=2)
    if not (args.md or args.json):
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
