# konis (*κόνις*, "fine dust")

An independent public archive of the official information and environmental data published
about the controlled detonation of degraded lead azide at the Iowa Army Ammunition Plant
(Middletown, Iowa) on 25 November 2026.

> **Unofficial and independent.** This is not public health or medical advice, and it is not
> affiliated with or endorsed by the EPA, the U.S. Army, or any state agency. For official
> information and guidance, go to:
> [EPA response site](https://response.epa.gov/site/site_profile.aspx?site_id=17211) ·
> [U.S. Army (ASC)](https://www.army.mil/asc) ·
> [Iowa HSEMD](https://homelandsecurity.iowa.gov/iowa-army-munitions-disposition-resources) ·
> [Iowa HHS](https://hhs.iowa.gov/health-prevention/environmental-health/lead-exposure-surveillance) ·
> [Illinois EPA](https://epa.illinois.gov/iowa-plant-updates.html) ·
> [Missouri DNR](https://dnr.mo.gov/iowa-lead-azide-detonation)

**Live status page:** <https://hefrock.github.io/konis/>: the latest lead readings, capture
health and archived documents, updated after every capture.

## Why this exists

Agencies publish updates about an event like this on web pages and maps that show only the
latest version. When a page changes, the earlier version is usually gone. konis keeps a copy
each time the content changes, so anyone can later check what was known, and when.

This has already mattered: the Army's public safety advisory for the detonation
(army.mil article 297039) stopped loading on 28 November. konis's copy, saved on 25 November,
is linked from the [status page](https://hefrock.github.io/konis/).

## What it collects

Every 30 minutes, konis checks and saves:

- **Official pages and documents** from the EPA, the U.S. Army, and state agencies in Iowa,
  Illinois and Missouri, including the PDFs they link to (sampling plans, permits, advisories,
  the Army's Environmental Assessment).
- **EPA's real-time airborne lead readings** from four "Xact" monitors placed south-west of the
  plant, the direction the wind was forecast to carry dust.
- **Regulatory air-quality monitors** (AirNow) and **airport weather** (Burlington and nearby).

A new copy is saved only when the visible text or links change, not for invisible
technical changes. Each saved copy is stored as received, with a fingerprint (a SHA-256 hash) that shows it has
not been altered since; `konis verify` re-checks every fingerprint. Three documented
exceptions: regional air-quality files are trimmed to the study area, anything that looks
like a password or access key is blanked out before saving, and files too large for the
repository are kept on a release page instead (details in [`CLAUDE.md`](CLAUDE.md)).
Nothing is filled in or smoothed: a gap stays a gap.

## What it has found so far (as of 27 December 2026)

- **Detonation time.** About 9:00 a.m. CST on 25 November (15:00 UTC), as the Army states. A
  public seismometer and microphone 37 km away recorded ground motion at 15:00:38 UTC and the
  air-pressure wave 104 seconds later, consistent with that time. Earlier Army advisories had
  announced the detonation for 20 November at noon.
- **Airborne lead (EPA Xact monitors).** Most readings are reported as 0. A few are small
  positive values; the highest so far is about 0.01 µg/m³. For comparison, the short-term
  screening level cited on EPA's map is 32 µg/m³. Three cautions:
  - EPA's public map rounds to one decimal place, so these small values appear there as "0.0".
  - EPA has not published the detection limit for these monitors, so a reported 0 cannot be
    read as "no lead", and a small positive value is not a confirmed detection.
  - EPA's map has shown no new readings since 27 November at 7:21 a.m. CST (13:21 UTC), after
    gaps of about 10 and 16 hours on 26-27 November. EPA has not said why; it does not mean
    the air was measured and found clean.
- **EPA's laboratory results.** EPA has published results in two places: on its response maps
  (archived since 1 December) and in six summary documents posted on its response site by
  26 December. Where both cover the same samples, they agree. As EPA published them:
  - **Air filters** collected during the event: all 39 locations reported as non-detect.
  - **Soil** away from buildings: lead in mg/kg before and after the detonation at 61
    locations. 57 are marked "below background" on the map, and 4 post-detonation results are
    still pending. EPA's soil document states its comparison level: "RML for Lead in soil is
    200 mg/kg".
  - **Water.** All 85 results from samples taken on 25 November are non-detect. Later samples
    include some low measured values, and so did some samples taken *before* the detonation:
    - public water system intakes: 40 pre-detonation results, all non-detect; 108 after, of
      which 8 (26-30 November) were measured at 1.02-7.47 µg/L;
    - lakes, rivers and creeks: 37 pre-detonation results, of which 5 (22-24 November) were
      measured at 1.01-7.54 µg/L; 191 after, of which 13 (all 26 November) were measured at up
      to 6.36 µg/L.
  - **Homes** (yard soil, tap water, indoor and outdoor dust), summarised by area. The highest
    values listed are in yard soil southwest 10-15 miles: up to 1,300 mg/kg after the detonation
    (up to 199 before). EPA's summary notes that "reporting limits were used where results came
    back non-detect".

  These are EPA's figures as published, copied with page references in
  [`data/seed/epa_results_pdfs_20261226.csv`](data/seed/epa_results_pdfs_20261226.csv). konis
  does not say what caused any value or whether any is a health concern: that is for EPA and
  state health agencies. EPA has not published detection limits for every result, and versions
  of its maps from before 1 December were not captured.
- **Army deposition model.** Before the detonation, the Army modelled lead settling on surfaces
  above EPA's floor-dust level (5 µg/ft²) over about 148 square miles, and above the
  window-sill level (100 µg/ft²) over about 27 square miles, in a band running south-west. This
  is a model, not a measurement. EPA's soil results above are measurements of what is in the
  soil.
- **What these monitors cannot tell us.** All four lead monitors sit on one line in the
  direction the wind blew that day, so there is no "not downwind" monitor to compare against.
  The regular particle monitors in the region measure dust, not lead, and none is in the
  direction the plume was expected to travel.

Full write-ups: [`docs/results/`](docs/results/). What went wrong and what it taught:
[`docs/lessons.md`](docs/lessons.md).

## Using the data

Everything is in this repository:

- [`data/raw/`](data/raw/): every captured page, file and data layer, as received.
- [`data/curated/`](data/curated/): tidy tables rebuilt from the raw files (lead readings,
  air quality, weather, capture health). Every row says which raw file it came from.
- [`data/seed/`](data/seed/): the few figures copied by hand from documents (for example the
  Army model areas), each citing its source file and page.
- **Gaps.** Two outages stopped captures: 11 December 04:47 to 12 December 03:07 UTC, and
  16 December 07:10 to 26 December 04:07 UTC. Airport weather and AirNow air quality for those
  windows were recovered later from the publishers' own archives (marked as backfilled in their
  records). Snapshots of official pages and EPA maps from those windows are missing.
- **Weekly releases** (`data-YYYY-MM-DD`, on the
  [releases page](https://github.com/Hefrock/konis/releases)) are fixed snapshots to cite: each
  has the tables as a zip and a list of every archived file with its fingerprint.
- Documents too large for the repository (the EPA sampling plan, the permit application and an
  Illinois lead booklet) are
  attached to the [`docs-archive`](https://github.com/Hefrock/konis/releases/tag/docs-archive)
  release.

## How long it runs

Every 30 minutes until all of these have happened: three dry days in a row at Burlington
airport, then a gusty day, and EPA or the Army publishing soil and air laboratory results.
Then once a day until 30 April 2027, when collection ends. If the lab results have not appeared
by 23 February 2027 (90 days after the detonation), it drops to once a day anyway. These rules
were set in advance ([ADR 0003](docs/adr/0003-capture-schedule.md),
[ADR 0017](docs/adr/0017-capture-backstop-90-days.md)).

## What konis does not do

- It does not measure anything itself, and it does not estimate anyone's exposure or risk.
- It does not replace official results. EPA and state laboratory results for air filters,
  soil, dust wipes and water are the evidence that matters; konis archives them when published.

## License

Code: [MIT](LICENSE). konis's own tables, notes and reports: [CC BY 4.0](LICENSE-DATA.md).
The archived pages, documents and data files are copies of other organizations' publications
and stay under their publishers' terms; see [LICENSE-DATA.md](LICENSE-DATA.md).

## For developers

How the pipeline works, how to run it, and the rules it follows are in
[`CLAUDE.md`](CLAUDE.md). Design decisions are recorded in [`docs/adr/`](docs/adr/), sources in
[`docs/sources.md`](docs/sources.md), and progress in [`docs/PROGRESS.md`](docs/PROGRESS.md).
