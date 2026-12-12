import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from konis.capture.engine import (
    CaptureError,
    canonical_json,
    fetch_arcgis_layer,
    fetch_page,
    normalize_page,
    run_capture,
    summarize,
)
from konis.capture.sources import Source
from konis.capture.store import RawStore

T = datetime(2026, 11, 25, 16, 0, tzinfo=UTC)


def test_unchanged_content_is_not_stored_twice(tmp_path):
    st = RawStore(tmp_path)
    a = st.save(source_id="s", key="k", ext="txt", content=b"x", fetched_at=T, manifest={})
    b = st.save(source_id="s", key="k", ext="txt", content=b"x", fetched_at=T, manifest={})
    assert a[0] and not b[0]
    assert len(list((tmp_path / "raw" / "s").rglob("*.txt"))) == 1


def test_change_bytes_drive_dedupe_but_raw_is_exact(tmp_path):
    st = RawStore(tmp_path)
    st.save(source_id="s", key="k", ext="html", content=b"A1", fetched_at=T, manifest={},
            change_bytes=b"A")
    stored, _, _ = st.save(source_id="s", key="k", ext="html", content=b"A2",
                           fetched_at=T.replace(minute=30), manifest={}, change_bytes=b"A")
    assert not stored
    (f,) = (tmp_path / "raw" / "s").rglob("*.html")
    assert f.read_bytes() == b"A1"


def test_manifest_has_provenance(tmp_path):
    st = RawStore(tmp_path)
    _, digest, path = st.save(source_id="s", key="k", ext="json", content=b"{}",
                              fetched_at=T, manifest={"url": "u", "tier": "T1"})
    man = json.loads(path.with_name(path.name.replace(".json", ".manifest.json")).read_text())
    assert man["sha256"] == digest and man["url"] == "u" and man["fetched_at_utc"]


def test_normalize_strips_aspnet_tokens():
    a = b'<input name="__VIEWSTATE" value="abc"><link href="s.css?dt=123">'
    b = b'<input name="__VIEWSTATE" value="xyz"><link href="s.css?dt=999">'
    assert normalize_page(a) == normalize_page(b)
    assert normalize_page(b"<p>lead 1</p>") != normalize_page(b"<p>lead 2</p>")


def test_canonical_json_is_order_independent():
    assert canonical_json({"a": 1, "b": 2}) == canonical_json({"b": 2, "a": 1})


class FakeResp:
    def __init__(self, content=b"", js=None, url="u"):
        self.content, self._js, self.url, self.headers = content, js, url, {}
        self.status_code = 200

    def json(self):
        return self._js


class FakeHttp:
    def __init__(self, responses):
        self.responses = responses

    def get(self, url, params=None, allow_404=False):
        key = (url, (params or {}).get("resultOffset"), (params or {}).get("returnCountOnly"))
        return self.responses[key] if key in self.responses else self.responses[url]


def test_placeholder_page_counts_as_empty():
    src = Source("x", "page", "u", must_contain=("lead",), min_bytes=1)
    with pytest.raises(CaptureError) as e:
        fetch_page(FakeHttp({"u": FakeResp(b"<p>Content not available</p>")}), src, T)
    assert e.value.status == "empty"


def test_arcgis_count_mismatch_is_error():
    u = "L"
    meta = {"fields": [{"name": "objectid", "type": "esriFieldTypeOID"}], "maxRecordCount": 2}
    http = FakeHttp({
        (u, None, None): FakeResp(js=meta),
        (f"{u}/query", None, "true"): FakeResp(js={"count": 3}),
        (f"{u}/query", 0, None): FakeResp(js={"features": [{}, {}],
                                              "exceededTransferLimit": False}),
    })
    with pytest.raises(CaptureError):
        fetch_arcgis_layer(http, Source("x", "arcgis_layer", u), T)


def test_arcgis_pages_until_done():
    u = "L"
    meta = {"fields": [{"name": "objectid", "type": "esriFieldTypeOID"}], "maxRecordCount": 2}
    http = FakeHttp({
        (u, None, None): FakeResp(js=meta),
        (f"{u}/query", None, "true"): FakeResp(js={"count": 3}),
        (f"{u}/query", 0, None): FakeResp(js={"features": [{}, {}],
                                              "exceededTransferLimit": True}),
        (f"{u}/query", 2, None): FakeResp(js={"features": [{}]}),
    })
    ((_, _body, extra),) = fetch_arcgis_layer(http, Source("x", "arcgis_layer", u), T)
    assert extra["feature_count_total"] == 3


def test_failures_are_logged_and_summarized(tmp_path, monkeypatch):
    from konis.capture import engine

    def boom(http, src, now):
        raise CaptureError("blocked", "HTTP 403", 403)

    monkeypatch.setattr(engine, "all_sources", lambda: (Source("x", "page", "u"),))
    monkeypatch.setitem(engine.FETCHERS, "page", boom)
    out = run_capture("r1", RawStore(tmp_path), http=object(), now=T)
    s = summarize(out)
    assert s["x"]["ok"] is False and s["x"]["failures"][0]["status"] == "blocked"
    assert list((tmp_path / "capture_log").rglob("r1.jsonl"))


def test_tokens_redacted_before_storage(tmp_path):
    tok = b"pk.eyJ1IjoiZXhhbXBsZSJ9.abcDEF123_-x"
    st = RawStore(tmp_path)
    _, _, path = st.save(source_id="s", key="k", ext="html", content=b"<a>" + tok + b"</a>",
                         fetched_at=T, manifest={})
    body = path.read_bytes()
    assert tok not in body and b"[REDACTED:mapbox_token]" in body
    man = json.loads(path.with_name(path.name.replace(".html", ".manifest.json")).read_text())
    assert man["redactions"][0]["kind"] == "mapbox_token"
    assert "upstream_sha256_before_redaction" in man


def _layer_http(features, edit_ms=1):
    u = "L"
    meta = {"fields": [{"name": "objectid", "type": "esriFieldTypeOID"}],
            "maxRecordCount": 1000, "editingInfo": {"dataLastEditDate": edit_ms}}
    return FakeHttp({
        (u, None, None): FakeResp(js=meta),
        (f"{u}/query", None, "true"): FakeResp(js={"count": len(features)}),
        (f"{u}/query", 0, None): FakeResp(js={"features": features}),
    })


def _feats(*oids, v=0):
    return [{"attributes": {"objectid": o, "v": v}} for o in oids]


def _save_all(st, items, t):
    for key, body, extra in items:
        state = extra.pop("_state", None)
        cb = extra.pop("_change_bytes", None)
        st.save(source_id="x", key=key, ext="json", content=body, fetched_at=t,
                manifest=extra, state=state, change_bytes=cb)


def test_arcgis_full_then_delta_then_full_on_edit_and_new_day(tmp_path):
    st, src = RawStore(tmp_path), Source("x", "arcgis_layer", "L")
    items = fetch_arcgis_layer(_layer_http(_feats(1, 2), 1), src, T, store=st)
    assert items[0][0] == "full"
    _save_all(st, items, T)

    items = fetch_arcgis_layer(_layer_http(_feats(1, 2, 3), 2), src, T, store=st)
    assert items[0][0] == "delta" and json.loads(items[0][1])["features"] == _feats(3)
    _save_all(st, items, T.replace(minute=30))

    # edited in place (no new rows, edit time moved): full snapshot
    items = fetch_arcgis_layer(_layer_http(_feats(1, 2, 3, v=9), 3), src, T, store=st)
    assert items[0][0] == "full"
    _save_all(st, items, T.replace(minute=45))

    # a row disappeared: full snapshot
    items = fetch_arcgis_layer(_layer_http(_feats(1, 3), 3), src, T, store=st)
    assert items[0][0] == "full"

    # next UTC day with no change: full requested, content identical so not stored again
    t2 = T.replace(day=26)
    items = fetch_arcgis_layer(_layer_http(_feats(1, 2, 3, v=9), 3), src, t2, store=st)
    assert items[0][0] == "full"


# ADR 0018: page change detection by visible text and links, from real captures (raw is
# immutable, K1). These two Iowa HHS copies differ only in nonces, element ids and scripts.
# Pinned to captures made before 1 Dec 2026: the live page really changed on 1 Dec (a notice
# banner was removed), so "first vs latest" is not a stable noise-only pair.
_HHS = sorted(p for p in Path(__file__).resolve().parents[1].glob(
    "data/raw/iowa_hhs_lead/2026-11-2*/*.html"))


def test_page_fingerprint_ignores_page_noise_in_real_captures():
    if len(_HHS) < 2:
        pytest.skip("real captures not present")
    from konis.capture.engine import page_fingerprint
    a, b = _HHS[0].read_bytes(), _HHS[-1].read_bytes()
    assert a != b
    assert page_fingerprint(a) == page_fingerprint(b)
    assert b"lead" in page_fingerprint(a).lower()


def test_page_fingerprint_sees_text_and_link_changes():
    from konis.capture.engine import page_fingerprint
    base = b'<html><head><script>var t=1;</script></head><body><p id="x1">Lead  advisory</p>' \
           b'<a href="/a.pdf?v=1">A</a></body></html>'
    noise = base.replace(b"var t=1", b"var t=2").replace(b'id="x1"', b'id="x2"') \
                .replace(b"?v=1", b"?v=9").replace(b"Lead  advisory", b"Lead\n advisory")
    assert page_fingerprint(base) == page_fingerprint(noise)
    assert page_fingerprint(base) != page_fingerprint(base.replace(b"advisory", b"update"))
    assert page_fingerprint(base) != page_fingerprint(
        base.replace(b"</body>", b'<a href="/results.pdf">Results</a></body>'))


def test_retired_source_is_not_fetched():
    from konis.capture.sources import SOURCES
    retired = [s.source_id for s in SOURCES if s.retired]
    assert retired == ["epa_water_sampling", "epa_soil_sampling", "army_article_297039"]


# Pinned to the last two captures before the sidebar fix (1 Dec 2026 17:09 UTC); later copies
# could reflect a real article change.
_ARMY = sorted(p for p in Path(__file__).resolve().parents[1].glob(
    "data/raw/army_article_297080/*/*.html") if p.name < "page__20261201T1700")


def test_army_top_stories_sidebar_is_ignored_in_real_captures():
    if len(_ARMY) < 2:
        pytest.skip("real captures not present")
    from konis.capture.engine import page_fingerprint
    a, b = _ARMY[-2].read_bytes(), _ARMY[-1].read_bytes()
    assert a != b
    assert page_fingerprint(a) == page_fingerprint(b)
    assert b"Disposition Map" in page_fingerprint(b)


def test_skipped_class_block_handles_nesting():
    from konis.capture.engine import page_fingerprint
    page = (b'<div class="main"><p>Advisory text</p></div><div class="top-stories">'
            b'<div><a href="/x">Story {n}</a></div><p>more {n}</p></div><p>Footer</p>')
    a, b = page.replace(b"{n}", b"1"), page.replace(b"{n}", b"2")
    assert page_fingerprint(a) == page_fingerprint(b)
    fp = page_fingerprint(a)
    assert b"Advisory text" in fp and b"Footer" in fp and b"Story" not in fp


def test_arcgis_token_required_is_blocked_not_error():
    src = Source("x", "arcgis_layer", "L")
    http = FakeHttp({"L": FakeResp(js={"error": {"code": 499, "message": "Token Required"}})})
    with pytest.raises(CaptureError) as e:
        fetch_arcgis_layer(http, src, T)
    assert e.value.status == "blocked"


def test_arcgis_empty_delta_ignores_lastEditDate_flip(tmp_path):
    """EPA's service alternates editingInfo.lastEditDate between two values (Dec 2026)."""
    st, src = RawStore(tmp_path), Source("x", "arcgis_layer", "L")

    def http(last):
        h = _layer_http(_feats(1, 2), 1)
        meta = {"fields": [{"name": "objectid", "type": "esriFieldTypeOID"}],
                "maxRecordCount": 1000,
                "editingInfo": {"dataLastEditDate": 1, "lastEditDate": last}}
        h.responses[("L", None, None)] = FakeResp(js=meta)
        return h

    stored = []
    for i, last in enumerate([10, 10, 11, 10, 11]):
        t = T.replace(minute=i)
        for key, body, extra in fetch_arcgis_layer(http(last), src, t, store=st):
            state = extra.pop("_state", None)
            cb = extra.pop("_change_bytes", None)
            ok, _, _ = st.save(source_id="x", key=key, ext="json", content=body, fetched_at=t,
                               manifest=extra, state=state, change_bytes=cb)
            stored.append((key, ok))
    # one full, one empty delta, then nothing new despite the flipping timestamp
    assert stored[0] == ("full", True)
    assert [ok for key, ok in stored[1:] if key == "delta"].count(True) == 1


def test_unreachable_host_fails_fast_for_rest_of_run(monkeypatch):
    import requests

    from konis.capture import engine
    calls = []

    def boom(url, **kw):
        calls.append(url)
        raise requests.ConnectTimeout("connect timed out")

    monkeypatch.setattr(engine.time, "sleep", lambda s: None)
    h = engine.Http(min_gap=0)
    monkeypatch.setattr(h.s, "get", boom)
    with pytest.raises(CaptureError):
        h.get("https://down.example/a")
    assert len(calls) == 3
    with pytest.raises(CaptureError) as e:
        h.get("https://down.example/b")
    assert "unreachable earlier" in e.value.detail and len(calls) == 3
