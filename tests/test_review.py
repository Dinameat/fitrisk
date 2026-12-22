"""v0.4: reviewer workflow, audit log, read-only HTML view."""
import json
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

import pytest

from fitrisk.cli import main as cli_main
from fitrisk.html_view import render
from fitrisk.review import (DECISIONS, ReviewError, latest_decisions, load_queue, read_log,
                            record_decision)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "synthetic_fit_specs.csv"
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


@pytest.fixture
def queue(tmp_path):
    out = tmp_path / "q.json"
    assert cli_main([str(DATA_PATH), "--json", str(out)]) == 0
    return load_queue(out)


@pytest.fixture
def log(tmp_path):
    return tmp_path / "decisions.jsonl"


def rec(queue, log, row="SYN-TEE-01/L", decision="request_remeasure", reviewer="R. Fictional",
        rationale="Chest over tolerance; remeasure first."):
    return record_decision(queue, log, row, decision, reviewer, rationale, now=T0)


def test_decision_recorded_with_context(queue, log):
    r = rec(queue, log)
    assert r["tool_status_at_decision"] == "flag_for_human_review"
    assert r["config_fingerprint"] == queue["config_fingerprint"]
    assert r["input_sha256"] == queue["input_sha256"]
    assert read_log(log) == [r]


@pytest.mark.parametrize("bad", ["approve", "Approved", "sign_off", "release_to_production", "pass"])
def test_approval_like_decisions_rejected(queue, log, bad):
    with pytest.raises(ReviewError, match="never approves"):
        rec(queue, log, decision=bad)
    assert not log.exists()


def test_no_allowed_decision_means_approval():
    assert not any(w in d for d in DECISIONS for w in ("approv", "sign", "release"))


def test_rationale_and_reviewer_required(queue, log):
    with pytest.raises(ReviewError, match="rationale"):
        rec(queue, log, rationale="ok")
    with pytest.raises(ReviewError, match="reviewer"):
        rec(queue, log, reviewer="  ")


def test_unknown_row_rejected(queue, log):
    with pytest.raises(ReviewError, match="not in this queue"):
        rec(queue, log, row="SYN-NOPE/XS")


def test_log_is_hash_chained_and_tamper_evident(queue, log):
    rec(queue, log)
    rec(queue, log, row="SYN-OVR-02/L", decision="request_data", rationale="Sleeve measurement missing.")
    lines = log.read_text().splitlines()
    first = json.loads(lines[0])
    first["decision"] = "dismiss_flag"
    log.write_text(json.dumps(first, sort_keys=True) + "\n" + lines[1] + "\n")
    with pytest.raises(ReviewError, match="integrity"):
        read_log(log)


def test_reordered_log_detected(queue, log):
    rec(queue, log)
    rec(queue, log, row="SYN-OVR-02/L", decision="request_data", rationale="Sleeve measurement missing.")
    a, b = log.read_text().splitlines()
    log.write_text(b + "\n" + a + "\n")
    with pytest.raises(ReviewError, match="integrity"):
        read_log(log)


def test_latest_decision_wins(queue, log):
    rec(queue, log)
    rec(queue, log, decision="accept_flag", rationale="Remeasure confirmed the chest issue.")
    assert latest_decisions(queue, read_log(log))["SYN-TEE-01/L"]["decision"] == "accept_flag"


def test_decision_goes_stale_when_config_changes(queue, log):
    rec(queue, log)
    changed = dict(queue, config_fingerprint="000000000000")
    assert latest_decisions(changed, read_log(log))["SYN-TEE-01/L"]["stale"] is True
    assert latest_decisions(queue, read_log(log))["SYN-TEE-01/L"]["stale"] is False


def test_queue_must_come_from_cli(tmp_path):
    p = tmp_path / "x.json"
    p.write_text("[]")
    with pytest.raises(ReviewError):
        load_queue(p)


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


def test_html_view_is_read_only_and_labelled(queue, log):
    rec(queue, log)
    page = render(queue, read_log(log))
    p = _Collector()
    p.feed(page)
    assert not {"form", "button", "input", "script", "select", "textarea"} & set(p.tags)
    assert "Synthetic demo. Read-only." in page
    assert "not probabilities" in page
    assert "request_remeasure" in page
    assert page.lower().count("approved") == 0


def test_html_escapes_user_text(queue, log):
    rec(queue, log, rationale="<script>alert('x')</script> remeasure please")
    page = render(queue, read_log(log))
    assert "<script>alert" not in page
    assert "&lt;script&gt;" in page
