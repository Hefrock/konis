"""Backfill capture gaps from archives that keep past data (ADR 0024).

`konis backfill` re-runs the normal fetchers for IEM ASOS (served by UTC day) and AirNow
hourly files (kept by date) "as of" past moments inside a gap, so every check, clip and
manifest field is the same as a live capture. Provenance stays honest:

- `fetched_at_utc` is the real time of the backfill request, never the past moment;
- the manifest adds `backfill: true` and `backfill_as_of` (the moment the fetcher was run for);
- only keys (hours, days) that the archive is missing are stored; anything already captured
  live is left alone, so a backfill never adds a second "revision" of a captured hour;
- `_latest.json` is not touched (the live run never fetches these keys again).

States of web pages and ArcGIS layers cannot be backfilled: there is no archive of them.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from konis.capture.engine import FETCHERS, IEM_SOURCE, CaptureError, Http, all_sources
from konis.capture.store import Outcome, RawStore

BACKFILLABLE = ("iem_asos", "airnow_hourly")


def present_keys(raw: Path, source_id: str) -> set[str]:
    """Keys already archived: AirNow 'YYYYMMDDHH' hours, IEM 'YYYY-MM-DD' days."""
    keys = set()
    for m in (raw / source_id).glob("*/*.manifest.json"):
        keys.add(json.loads(m.read_text())["key"])
    return keys


def as_of_times(source_id: str, missing: list[str]) -> list[datetime]:
    """Moments at which the live fetcher would have fetched the missing keys.

    IEM: a fetch at `now` covers the two UTC days before it. AirNow: a fetch at `now` covers
    the four completed hours before it. Each moment covers the earliest uncovered key onward.
    """
    out: list[datetime] = []
    covered: set[str] = set()
    for k in sorted(missing):
        if k in covered:
            continue
        if source_id == "iem_asos":
            d = datetime.strptime(k, "%Y-%m-%d").replace(tzinfo=UTC)
            out.append(d + timedelta(days=2))
            covered |= {(d + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)}
        else:
            h = datetime.strptime(k, "%Y%m%d%H").replace(tzinfo=UTC)
            out.append(h + timedelta(hours=4))
            covered |= {(h + timedelta(hours=i)).strftime("%Y%m%d%H") for i in range(4)}
    return out


def run_backfill(source_id: str, start: datetime, end: datetime, run_id: str,
                 store: RawStore | None = None, http: Http | None = None,
                 now=lambda: datetime.now(UTC)) -> list[Outcome]:
    if source_id not in BACKFILLABLE:
        raise ValueError(f"{source_id} cannot be backfilled (no archive of past states)")
    store = store or RawStore()
    http = http or Http()
    src = IEM_SOURCE if source_id == "iem_asos" else next(
        s for s in all_sources() if s.source_id == source_id)
    have = present_keys(store.raw, source_id)
    step = timedelta(days=1) if source_id == "iem_asos" else timedelta(hours=1)
    fmt = "%Y-%m-%d" if source_id == "iem_asos" else "%Y%m%d%H"
    wanted, t = [], start
    while t < end:
        if t.strftime(fmt) not in have:
            wanted.append(t.strftime(fmt))
        t += step
    outcomes: list[Outcome] = []
    saved_sites: set[str] = set()
    for as_of in as_of_times(source_id, wanted):
        try:
            items = FETCHERS[src.kind](http, src, as_of)
        except CaptureError as e:
            o = Outcome(run_id, source_id, f"as_of:{as_of:%Y%m%dT%H}", src.url,
                        now().isoformat(), e.status, e.http_status, detail=e.detail,
                        tier=src.tier)
            store.log(o)
            outcomes.append(o)
            continue
        for key, body, extra in items:
            if key == "sites":
                import hashlib
                h = hashlib.sha256(body).hexdigest()
                if h in saved_sites:
                    continue
                saved_sites.add(h)
            elif key not in wanted:
                continue  # already captured live: leave it alone
            fetched = now()
            man = {"url": src.url, "publisher": src.publisher, "tier": src.tier,
                   "kind": src.kind, "run_id": run_id, "backfill": True,
                   "backfill_as_of": as_of.isoformat(), **extra}
            stored, digest, path = store.save(source_id=source_id, key=key, ext=src.ext,
                                              content=body, fetched_at=fetched, manifest=man,
                                              update_latest=False)
            if key != "sites":
                have.add(key)
                wanted.remove(key)
            o = Outcome(run_id, source_id, key, extra.get("upstream_url", src.url),
                        fetched.isoformat(), "stored" if stored else "unchanged", 200,
                        len(body), digest, str(path) if path else None, tier=src.tier)
            store.log(o)
            outcomes.append(o)
    return outcomes
