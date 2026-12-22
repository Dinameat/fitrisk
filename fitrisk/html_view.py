"""Read-only HTML view of the review queue plus recorded human decisions.

Static file, no JavaScript, no forms, no buttons: decisions are recorded with
`python -m fitrisk.review record`, never from this page.

Usage: python -m fitrisk.html_view --queue q.json [--log decisions.jsonl] --out queue.html
"""
import argparse
import html
import sys
from pathlib import Path

from .review import ReviewError, latest_decisions, load_queue, read_log

STATUS_LABEL = {
    "flag_for_human_review": ("Flag for human review", "flag"),
    "data_incomplete_review_inputs": ("Inputs incomplete", "data"),
    "signals_below_flag_threshold": ("Signals below threshold", "watch"),
    "no_rule_triggered": ("No rule triggered (not an approval)", "none"),
}

CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;margin:2rem auto;max-width:1100px;color:#1d1d1f;padding:0 1rem}
.banner{background:#fff4e5;border:1px solid #f0c36d;padding:.8rem 1rem;border-radius:8px;margin-bottom:1rem}
.meta{color:#555;font-size:.9rem;margin-bottom:1rem}
table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{border-bottom:1px solid #e5e5e5;padding:.55rem .5rem;text-align:left;vertical-align:top}
th{background:#fafafa}
.pill{display:inline-block;padding:.1rem .5rem;border-radius:999px;font-size:.8rem;white-space:nowrap}
.flag{background:#fde2e1;color:#8a1c14}.data{background:#fff1cc;color:#7a5200}
.watch{background:#e6f0ff;color:#1d4f91}.none{background:#eee;color:#444}
.stale{color:#8a1c14;font-weight:600}
ul{margin:.2rem 0;padding-left:1.1rem}
code{font-size:.85em}
"""


def _e(x):
    return html.escape(str(x))


def render(queue, records=()):
    latest = latest_decisions(queue, list(records))
    rows = []
    for r in queue["results"]:
        label, cls = STATUS_LABEL.get(r["status"], (r["status"], "none"))
        drivers = "".join(f"<li><code>{_e(d['rule'])}</code> [{_e(d['pom'])}] +{_e(d['points'])}: {_e(d['detail'])}</li>"
                          for d in r["drivers"]) or "<li>none triggered with the data provided</li>"
        issues = "".join(f"<li>{_e(i['field'])}: {_e(i['issue'])}</li>" for i in r["data_issues"]) or "<li>none</li>"
        d = latest.get(r["key"])
        if d is None:
            decision = "<em>awaiting review</em>"
        else:
            decision = (f"<strong>{_e(d['decision'])}</strong> by {_e(d['reviewer'])}<br>"
                        f"<small>{_e(d['timestamp_utc'])}</small><br>{_e(d['rationale'])}")
            if d["stale"]:
                decision += '<br><span class="stale">Stale: made on different inputs or config</span>'
        rows.append(f"<tr><td><strong>{_e(r['key'])}</strong></td>"
                    f"<td><span class='pill {cls}'>{_e(label)}</span></td>"
                    f"<td>{_e(r['score'])}<br><small>points, not a probability</small></td>"
                    f"<td>{_e(r['confidence'])}<br><small>{_e(r['confidence_reason'])}</small></td>"
                    f"<td><ul>{drivers}</ul></td><td><ul>{issues}</ul></td><td>{decision}</td></tr>")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FitRisk review queue (synthetic demo)</title><style>{CSS}</style></head><body>
<h1>FitRisk review queue</h1>
<div class="banner"><strong>Synthetic demo. Read-only.</strong> All rows are fictional. Scores are review-priority
points, not probabilities. Nothing on this page is an approval; a person decides every row, outside this view.</div>
<div class="meta">Input <code>{_e(queue.get('input_file', '?'))}</code> ({_e(queue.get('input_sha256', '?'))}) ·
config <code>{_e(queue['config_fingerprint'])}</code> · tolerance adjustments
{'on' if queue.get('adjustments_enabled') else 'off'}</div>
<table><thead><tr><th>Row</th><th>Tool status</th><th>Score</th><th>Evidence coverage</th><th>Drivers</th>
<th>Missing or inconsistent data</th><th>Human decision</th></tr></thead><tbody>
{''.join(rows)}
</tbody></table></body></html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True)
    ap.add_argument("--log")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        queue = load_queue(args.queue)
        records = read_log(args.log) if args.log else []
    except ReviewError as exc:
        print(f"Rejected: {exc}", file=sys.stderr)
        return 2
    Path(args.out).write_text(render(queue, records), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
