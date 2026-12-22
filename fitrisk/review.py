"""Reviewer workflow: record human decisions beside flags, in an append-only log.

The tool RECORDS a person's decision; it never makes one. There is deliberately
no approve / sign-off / release decision. Each record is tied to the exact queue
it was made on (config fingerprint + input file hash), so a decision made on old
data or old rules shows up as stale rather than silently carrying over.

Usage:
  python -m fitrisk.review record --queue q.json --log decisions.jsonl \\
      --row SYN-TEE-01/L --decision request_remeasure --reviewer "R. Example" \\
      --rationale "Chest 1.6 cm over; remeasure two samples before deciding."
  python -m fitrisk.review status --queue q.json --log decisions.jsonl
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DECISIONS = {
    "accept_flag": "Reviewer agrees this row needs action before production",
    "dismiss_flag": "Reviewer judges the flag does not need action (rationale required)",
    "request_remeasure": "Measurements should be taken again",
    "request_data": "Missing or inconsistent inputs must be supplied first",
    "defer": "Not decided yet; parked with a reason",
}
FORBIDDEN_WORDS = ("approve", "approved", "sign_off", "signoff", "release", "pass")
MIN_RATIONALE = 10


class ReviewError(ValueError):
    pass


def load_queue(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "results" not in data or "config_fingerprint" not in data:
        raise ReviewError("queue must be the JSON written by `python -m fitrisk.cli ... --json`")
    return data


def _record_hash(rec):
    body = {k: v for k, v in rec.items() if k != "record_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]


def read_log(log_path):
    path = Path(log_path)
    if not path.exists():
        return []
    records, prev = [], None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("prev_sha256") != prev or rec.get("record_sha256") != _record_hash(rec):
            raise ReviewError(f"audit log integrity check failed at line {n}: log was edited or reordered")
        records.append(rec)
        prev = rec["record_sha256"]
    return records


def record_decision(queue, log_path, row, decision, reviewer, rationale, now=None):
    decision = (decision or "").strip().lower()
    if any(w in decision for w in FORBIDDEN_WORDS):
        raise ReviewError(f"'{decision}' is not a FitRisk decision. FitRisk never approves or signs off; "
                          "production decisions are made outside this tool.")
    if decision not in DECISIONS:
        raise ReviewError(f"decision must be one of {sorted(DECISIONS)}")
    if not (reviewer or "").strip():
        raise ReviewError("reviewer is required")
    if len((rationale or "").strip()) < MIN_RATIONALE:
        raise ReviewError(f"rationale is required (at least {MIN_RATIONALE} characters)")
    by_key = {r["key"]: r for r in queue["results"]}
    if row not in by_key:
        raise ReviewError(f"row {row!r} is not in this queue")
    prior = read_log(log_path)
    rec = {
        "timestamp_utc": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
        "row": row,
        "decision": decision,
        "reviewer": reviewer.strip(),
        "rationale": rationale.strip(),
        "tool_status_at_decision": by_key[row]["status"],
        "tool_score_at_decision": by_key[row]["score"],
        "config_fingerprint": queue["config_fingerprint"],
        "input_sha256": queue.get("input_sha256"),
        "prev_sha256": prior[-1]["record_sha256"] if prior else None,
    }
    rec["record_sha256"] = _record_hash(rec)
    with Path(log_path).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec


def latest_decisions(queue, records):
    """Latest record per row, marked stale if made on a different config or input."""
    out = {}
    for rec in records:
        stale = (rec["config_fingerprint"] != queue["config_fingerprint"]
                 or rec.get("input_sha256") != queue.get("input_sha256"))
        out[rec["row"]] = dict(rec, stale=stale)
    return out


def status_table(queue, records):
    latest = latest_decisions(queue, records)
    lines = ["| Row | Tool status | Human decision | Reviewer | Current? |", "|---|---|---|---|---|"]
    for r in queue["results"]:
        d = latest.get(r["key"])
        if d is None:
            lines.append(f"| {r['key']} | {r['status']} | awaiting review | | |")
        else:
            lines.append(f"| {r['key']} | {r['status']} | {d['decision']} | {d['reviewer']} | "
                         f"{'STALE: inputs or config changed' if d['stale'] else 'yes'} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record and view human review decisions")
    sub = ap.add_subparsers(dest="cmd", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("--queue", required=True)
    rec.add_argument("--log", required=True)
    rec.add_argument("--row", required=True)
    rec.add_argument("--decision", required=True, help=", ".join(sorted(DECISIONS)))
    rec.add_argument("--reviewer", required=True)
    rec.add_argument("--rationale", required=True)
    st = sub.add_parser("status")
    st.add_argument("--queue", required=True)
    st.add_argument("--log", required=True)
    args = ap.parse_args(argv)
    try:
        queue = load_queue(args.queue)
        if args.cmd == "record":
            r = record_decision(queue, args.log, args.row, args.decision, args.reviewer, args.rationale)
            print(f"Recorded {r['decision']} on {r['row']} by {r['reviewer']} ({r['record_sha256']})")
        else:
            print(status_table(queue, read_log(args.log)))
    except ReviewError as exc:
        print(f"Rejected: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
