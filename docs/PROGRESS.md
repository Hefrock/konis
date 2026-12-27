# Progress

## Stage 0: capture (25 Nov 2026)
Status: running on main (:07/:37, watchdog :52). First GitHub run 23:07 UTC: 17/17 ok.

## Stage 1: curated tables (started 25 Nov 2026)
Done: uv + polars with uv.lock; `konis parse` builds `data/curated/xact_lead.csv` (ADR 0006)
and `data/curated/ingestion_health.csv`; deterministic rebuild checked in CI; runs after each
capture. Illinois EPA PDFs added as sources.
Evidence: 55 offline tests; 326 Xact rows from 4 stations at first build.
Open: detonation time (BLOCKERS); EPA detection limit (draft request).
Done 26 Nov: AirNow curated table (ADR 0007), great-circle geometry with tests; capture check
for full-size files with no study-box rows.
Done 26 Nov: linked-document harvester with release-asset storage for large files (ADR 0008);
ADR 0009 pre-registered Xact x wind analysis drafted (PROPOSED).
Done 26 Nov: weather_obs curated table from METAR + IEM ASOS (ADR 0010).
Done 26 Nov: seismic/infrasound detonation-time check (ADR 0011): ~15:00:32 UTC, preliminary.
Done 26 Nov: ADR 0009 accepted and run; primary estimate undefined (no non-downwind station),
descriptive counts in docs/results/xact-wind-c3bca34.md.
ADR 0012 accepted 26 Nov 13:20Z (Part A exploratory; Part B prospective, data after 13:20Z).
Done 26 Nov: ADR 0012 Part A report (docs/results/transect-partA-da11702.md) and Part B
episode detector in ingest-live (no episode yet; 25 Nov was wet at KBRL).
Next: owner sends EPA request; PurpleAir key; dashboard, 7-day baseline, then HRRR and seismic.

Done 27 Nov: Missouri and Army ASC sources (ADR 0013); detonation time confirmed by the Army.
OpenAQ checked: no coverage within 50 km; low-cost sensors out of scope.
Done 27 Nov: two-in-a-row alerts (ADR 0014); Army 24 Nov model figures transcribed to data/seed/.

## Planned improvements (agreed 27 Nov 2026, in order)
1. DONE 27 Nov (repo-pincer audit: 6/22 claims confirmed; 4 High findings fixed). README rewrite: plain-language, human-readable account of what konis collects, what it
   found and its limits; drop handoff features that were not built (plume DiD on PM monitors,
   PurpleAir, resuspension gauge). Technical detail moves to CLAUDE.md / docs/, not the README.
   Fact-check every claim against docs/adr, docs/sources.md and the data.
2. DONE 27 Nov (ADR 0015; Zenodo link is an owner action). Tagged data releases (weekly), optionally archived to Zenodo for a DOI (owner links Zenodo).
3. Reduce backup-trigger cost once GitHub's scheduler is reliable (owner: disable/re-enable
   ingest-live and watchdog in Actions), then remove or slow the hourly backup.
4. DONE 27 Nov (ADR 0016; owner enables Pages). Simple public status page (GitHub Pages) instead of the full Streamlit dashboard.
Not planned: more sensor sources or analyses (diminishing returns; EPA lab results are the
key pending evidence, watched by the harvester).
Licenses added 27 Nov: MIT for code; CC BY 4.0 for konis-created data/docs; third-party captures keep publishers' terms.
28 Nov: no new Xact readings since 27 Nov 13:21 UTC; EPA request updated. Workflow actions bumped to Node 24 majors.
28 Nov: status page notes when the Xact layer is checked but stale (>= 6 h); README re-audited
(as-of 28 Nov, Xact pause, stored-as-received exceptions). `konis verify` added: 260/260 raw
files and 3/3 docs-archive assets match their manifests. The weekly release now runs
`konis verify` first and stops if anything fails. GitHub's schedule fired twice on 28 Nov
(01:24, 09:22 UTC); the hourly backup is still needed.
28 Nov: the first release run with verify stopped on a real gap: the ADR 0011 seismic waveform
(N4.N41A, 1.3 MB) was never committed because `.gitignore` excluded `*.mseed`. Committed the
original file (sha256 matches its 26 Nov manifest) and allowed `*.mseed` under data/raw.
29 Nov: external cron (cron-job.org) dispatches ingest-live at :07/:37; Claude backup disabled.
ADR 0017 (proposed) 90-day backstop. ADR 0018: pages change only when visible text or links
change (39 stored iepa_updates versions were 1 distinct page); army_article_297039 retired (404).
1 Dec: found 4 EPA result layers not captured (air cassettes 39 "NON DETECT", water 64 ND + 5 pending,
soil 66 submissions, 61 non-structure soil points); added as sources (ADR 0019). Owner to decide
whether ADR 0003 condition 3 (soil and air lab results published) is met. KBRL 29 Nov wet, 30 Nov dry.
1 Dec: curated epa_sampling_results table and status-page section (ADR 0020); EPA request redrafted
for detection limits, background values and pending results.
7 Dec: EPA water-results layer went private 4 Dec 22:07 UTC (retired, BLOCKERS); new public soil
results table (117 lead results, mg/kg, pre/post, qualifiers) and water-locations layer added
(ADR 0021). KBRL dry 30 Nov-3 Dec; the 4 Dec gust came during rain, so no Part B episode.
Weekly release data-2026-12-07 published (schedule ran ~13.5 h late again).
12 Dec: capture gap 11 Dec 04:47 to 12 Dec 03:07 UTC: response.epa.gov connect timeouts pushed
runs past the 25-min job limit (ADR 0022: fail-fast hosts, single crash issue). EPA soil-
submissions layer went private during the gap (retired). EPA web map description (9 Dec) now
names the water, air-cassette, Xact and soil layers.
26 Dec: 10-day outage found: 16 Dec 07:37 to 26 Dec, every run blocked by the 10 MiB guard
(curated airnow_hourly.csv); alerts were auto-closed by unpushed runs. Fix: weekly AirNow files,
healthy = pushed (ADR 0023). To do: backfill IEM ASOS and AirNow for the gap (owner OK); split
weather_obs.csv before ~mid-Feb.
27 Dec: backfill (ADR 0024): IEM ASOS 16-23 Dec (8 days; IEM itself lacks KBRL on 16 Dec and some hours
at other stations) and AirNow 252 hours (11 Dec 04-22 and 16 Dec 07 to 25 Dec 23 UTC), run backfill-20261227-gap.
Not recoverable: page/layer/METAR states in both outages.
27 Dec: six EPA results PDFs (26 Dec) cross-checked against layers (agree where they overlap);
selected figures in data/seed/epa_results_pdfs_20261226.csv; README and status page updated
(ADR 0025). Water: 25 Nov all ND; later and some pre-detonation samples have measured values.
27 Dec: README and status page restructured for general readers (at-a-glance results first,
glossary, technical detail lower). ADR 0003 conditions: dry spell then gust occurred (first 10 Dec
12:53 UTC, KBRL 8.7 m/s after dry 7-9 Dec); EPA soil/air results published. Owner to confirm move
to daily capture.
