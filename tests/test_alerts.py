import json

import pytest

from konis.alerts import decide, previous_status


@pytest.mark.parametrize("ok,prev,has,expect", [
    (False, False, False, "open"),    # second failure in a row
    (False, True, False, "none"),     # first failure: wait
    (False, None, False, "none"),     # no history: wait
    (False, False, True, "none"),     # already open: no comment spam
    (True, True, True, "close"),      # second success in a row
    (True, False, True, "none"),      # first success after failure: keep open
    (True, True, False, "none"),
])
def test_decide(ok, prev, has, expect):
    assert decide(ok, prev, has) == expect


def _log(root, day, run, rows):
    d = root / day
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{run}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_previous_status_uses_latest_earlier_run(tmp_path):
    _log(tmp_path, "2026-11-26", "r1", [{"source_id": "a", "status": "stored",
                                         "fetched_at_utc": "2026-11-26T10:00:00+00:00"}])
    _log(tmp_path, "2026-11-26", "r2", [{"source_id": "a", "status": "error",
                                         "fetched_at_utc": "2026-11-26T11:00:00+00:00"},
                                        {"source_id": "b", "status": "stored",
                                         "fetched_at_utc": "2026-11-26T11:00:00+00:00"}])
    _log(tmp_path, "2026-11-26", "r3", [{"source_id": "a", "status": "stored",
                                         "fetched_at_utc": "2026-11-26T12:00:00+00:00"}])
    assert previous_status("a", "r3", tmp_path) is False   # r2 failed
    assert previous_status("a", "r4", tmp_path) is True    # r3 ok
    assert previous_status("b", "r9", tmp_path) is True
    assert previous_status("zzz", "r9", tmp_path) is None


def test_mixed_outcomes_in_one_run_count_as_failed(tmp_path):
    _log(tmp_path, "2026-11-26", "r1", [
        {"source_id": "a", "status": "stored", "fetched_at_utc": "2026-11-26T10:00:00+00:00"},
        {"source_id": "a", "status": "error", "fetched_at_utc": "2026-11-26T10:00:05+00:00"}])
    assert previous_status("a", "r2", tmp_path) is False


@pytest.mark.parametrize("pushed,closes", [(True, True), (False, False)])
def test_stale_issue_closes_only_after_a_push(monkeypatch, pushed, closes):
    """16-26 Dec 2026: blocked pushes closed the watchdog's issue 40 times (ADR 0023)."""
    from konis import alerts
    calls = []
    monkeypatch.setattr(alerts, "_open_issues", lambda: {"capture stale": 7})
    monkeypatch.setattr(alerts, "_gh", lambda *a: calls.append(a) or "")
    monkeypatch.setattr(alerts, "previous_status", lambda *a, **k: True)
    alerts.raise_alerts({"src": {"ok": True}}, "r1", "u", pushed=pushed)
    closed = [c for c in calls if c[:3] == ("issue", "close", "7")]
    assert bool(closed) is closes
