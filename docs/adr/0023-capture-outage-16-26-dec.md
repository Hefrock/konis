# ADR 0023: 10-day capture outage (16-26 Dec 2026): file size guard, hidden alerts

Status: accepted (26 Dec 2026). Curated file layout and alerting only; no analysis definition
changes.

## What happened

- **Guard tripped.** `data/curated/airnow_hourly.csv` grew past the 10 MiB per-file push guard
  (`konis guard`; ADR 0005 growth budget). It was 10,485,543 bytes on `main`, 217 bytes under
  the limit, and the next run tipped it over.
- **Nothing reached `main`.** From the 16 Dec 07:37 UTC run onward, every `ingest-live` run
  captured normally, committed locally, and was then stopped by the guard before pushing. That
  was 552 runs to 26 Dec 02:07 UTC. Each runner's commit was discarded with the runner.
- **Gap.** The last capture on `main` is from **16 Dec 07:10 UTC**. The gap runs from then
  until the first run after this fix is merged. It stays a gap (K6).
- **Alerts hidden.** The watchdog saw the stale archive and opened "capture stale" 40 times.
  Each time the next capture run closed it within minutes ("Captures resumed"), because the
  alert step only checked per-source fetch results, which were fine. A failed push was not
  treated as a failure, so the alerts were hidden.
- **Weekly release.** `data-2026-12-21` was built from the frozen 16 Dec state.

## Decision

1. **Weekly AirNow files.** The curated AirNow table is written as one CSV per ISO week of
   `valid_hour_utc`: `data/curated/airnow_hourly_YYYY-Www.csv`, about 1-4 MB each. Files for
   weeks no longer present, and the old single file, are removed on every rebuild, so the
   folder always matches the rebuild (K3). Nothing else in the code reads this table.
2. **Healthy means pushed.** `ingest-live` passes `KONIS_PUSHED`, which is true only when the
   push step succeeded.
   - The watchdog's "capture stale" issue is closed only after a successful push.
   - A run that captured but did not push now comments on, or opens, the single "capture run
     crashed" issue (ADR 0022), naming the guard's outcome.
3. **Watch the next file.** `weather_obs.csv` is 2.3 MB and grows about 150 KB a day, so it
   would reach the guard around mid-February 2027. The same weekly split should be applied to
   it before then. This is noted here and tracked in PROGRESS.

## Recoverable and lost data

- **Recoverable from official archives:**
  - IEM ASOS airport weather, which is served by day.
  - AirNow hourly files, which the AirNow file server keeps by date.

  Each needs a backfill run with provenance; this is a separate, owner-approved step.
- **Not recoverable:** the 30-minute states of official pages, EPA layers and METAR between
  16 Dec 07:10 UTC and the fix. The first run after the fix captures their current state.
  Changes that happened and were reversed in between are lost.
