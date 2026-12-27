# ADR 0024: Backfilling capture gaps from official archives

Status: accepted (27 Dec 2026, owner request). Adds a capture path; no analysis definition
changes.

## Context

The outages of 11-12 Dec (ADR 0022) and 16-26 Dec (ADR 0023) lost every capture in those
windows. Two sources keep past data in official archives:
- **IEM ASOS** airport weather, served by UTC day;
- **AirNow** hourly national files, kept by date on its file server.

No other source has an archive of past states: web pages, ArcGIS layers and METAR.

## Decision

`konis backfill --source iem_asos|airnow_hourly --start … --end …`
(`src/konis/capture/backfill.py`) re-runs the normal fetchers "as of" past moments inside a
gap. Every check, the AirNow study-box clip (ADR 0002) and the manifest fields are the same as
in a live capture.

- **Honest provenance (K1, K4).**
  - `fetched_at_utc` is the real time of the request.
  - The manifest adds `backfill: true` and `backfill_as_of`, the moment the fetcher was run
    for.
  - The run is logged as `backfill-…` in `data/capture_log/`.
- **Only missing keys.** Only hours or days the archive lacks are stored. Anything captured
  live is left alone, so a backfill never adds a second "revision" of a captured hour. Files
  that changed since the live capture are kept as published at backfill time.
- **No `_latest.json` updates.** The live run never fetches these keys again, and leaving the
  file alone avoids conflicts with the capture bot.
- **Only these two sources.** Pages and layers cannot be backfilled; their gaps stay gaps
  (K6).

## Run of 27 Dec 2026

- **IEM ASOS:** 16-23 Dec, 8 days. 16 Dec is incomplete at the source: IEM has no Burlington
  (KBRL) rows, and the other stations have 21-22 of 24 hours. 19 and 23 Dec are complete. The
  source's gap is kept as is.
- **AirNow hourly:** the missing hours of 11 Dec 04:00-22:00 and 16 Dec 07:00 to
  25 Dec 23:00 UTC. Counts are in `docs/PROGRESS.md`.

The parsers treat these rows like any other: same revision rules, with provenance pointing at
the backfilled raw files.
