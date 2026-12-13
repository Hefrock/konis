# ADR 0022: Capture outage of 11-12 Dec 2026, and fail-fast access

Status: accepted (12 Dec 2026). Capture robustness and alerting only; no analysis definition
changes.

## What happened

- **EPA site down.** From about 03:00 UTC on 11 Dec, response.epa.gov stopped accepting
  connections.
  - Each request to it waited up to 210 s: 3 attempts × a 60 s timeout, plus pauses between
    them.
  - The two EPA response pages and the linked-document harvester, which fetches several files
    from the same host, made those waits add up.
- **Runs killed.** By 05:07 UTC every `ingest-live` run hit the 25-minute job limit and was
  cancelled. A cancelled run commits nothing, so every other source's capture in those runs
  was lost too, weather and AirNow included.
- **Gap.** About 22 hours of runs were lost, from the last good commit at
  **11 Dec 04:47 UTC** to the first good run starting **12 Dec 03:07 UTC**. The gap stays a
  gap (K6). Whatever changed and changed back in that window is not in the archive.
  - IEM ASOS weather is fetched by completed UTC day (yesterday and the day before, every run),
    so the scheduled runs refill it without manual work. 11 Dec was captured on 12 Dec 03:17
    and 10:10 UTC with all 24 hours for all five stations. 12 Dec 00:00-03:07 UTC is fetched
    on 13 Dec. Hourly airport weather therefore has no lasting gap.
  - METAR, AirNow and page states from those hours are not recoverable.
- **Alert spam.** Alerts did fire, but noisily: one "capture run crashed" issue per run
  (46 in all). The watchdog's "capture stale" issue opened and later closed.
- **Soil layer went private.** During the gap, `IAAAP_Soil_Sampling_Location` (ADR 0019) began
  answering "Token Required". The last copy is from 11 Dec 04:38 UTC; the first blocked fetch
  was 12 Dec 03:08 UTC.

## Decision

1. **Fail fast on unreachable hosts.** `Http` uses a 10 s connect timeout and keeps the 60 s
   read timeout. After a host fails to connect on all three attempts, later requests to that
   host in the same run fail at once with "host unreachable earlier in this run". The worst
   case for a dead host is now about 1 minute per run, not about 4 minutes per request.
2. **One crash issue at a time.** `ingest-live` keeps one open "capture run crashed" issue.
   Later crashes add a comment, and the next run that produces a summary closes it.
3. **Retire the soil-submissions layer.** `epa_soil_sampling` is retired with a dated reason
   (ADR 0018) and logged in `docs/BLOCKERS.md`, as for the water layer (ADR 0021). It is not
   worked around (K7).
