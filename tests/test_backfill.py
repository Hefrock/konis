import json
from datetime import UTC, datetime

from konis.capture import backfill
from konis.capture.engine import IEM_SOURCE
from konis.capture.store import RawStore


def test_as_of_times_cover_missing_keys():
    t = backfill.as_of_times("airnow_hourly", ["2026121607", "2026121608", "2026121612"])
    assert t == [datetime(2026, 12, 16, 11, tzinfo=UTC), datetime(2026, 12, 16, 16, tzinfo=UTC)]
    d = backfill.as_of_times("iem_asos", ["2026-12-16", "2026-12-17", "2026-12-18"])
    assert d == [datetime(2026, 12, 18, tzinfo=UTC), datetime(2026, 12, 20, tzinfo=UTC)]


def test_backfill_stores_only_missing_with_honest_provenance(tmp_path, monkeypatch):
    st = RawStore(tmp_path)
    # day 16 is already archived live; 17 and 18 are missing
    st.save(source_id="iem_asos", key="2026-12-16", ext="csv", content=b"station\nlive",
            fetched_at=datetime(2026, 12, 17, 1, tzinfo=UTC), manifest={})
    latest_before = (tmp_path / "raw/iem_asos/_latest.json").read_text()

    def fake(http, src, now):
        days = [(now.replace(day=now.day - 2)), (now.replace(day=now.day - 1))]
        return [(d.strftime("%Y-%m-%d"), b"station\nx", {"rows": 1}) for d in days]

    monkeypatch.setitem(backfill.FETCHERS, IEM_SOURCE.kind, fake)
    real = datetime(2026, 12, 27, 5, tzinfo=UTC)
    out = backfill.run_backfill("iem_asos", datetime(2026, 12, 16, tzinfo=UTC),
                                datetime(2026, 12, 19, tzinfo=UTC), "bf", store=st,
                                http=object(), now=lambda: real)
    assert sorted(o.key for o in out) == ["2026-12-17", "2026-12-18"]
    mans = [json.loads(p.read_text()) for p in (tmp_path / "raw/iem_asos").glob("*/*.manifest.json")]
    bf = [m for m in mans if m.get("backfill")]
    assert {m["key"] for m in bf} == {"2026-12-17", "2026-12-18"}
    assert all(m["fetched_at_utc"] == real.isoformat() for m in bf)
    assert all("backfill_as_of" in m for m in bf)
    assert (tmp_path / "raw/iem_asos/_latest.json").read_text() == latest_before
