# konis (*κόνις*, "fine dust")

An independent public archive of what the EPA, the U.S. Army and state agencies have published
about the controlled detonation of degraded lead azide at the Iowa Army Ammunition Plant
(Middletown, Iowa) on 25 November 2026.

> **Unofficial and independent.** This is not public health or medical advice, and it is not
> affiliated with or endorsed by the EPA, the U.S. Army, or any state agency. For health
> questions and official guidance, go to:
> [Iowa HHS](https://hhs.iowa.gov/health-prevention/environmental-health/lead-exposure-surveillance) ·
> [EPA response site](https://response.epa.gov/site/site_profile.aspx?site_id=17211) ·
> [U.S. Army (ASC)](https://www.army.mil/asc) ·
> [Iowa HSEMD](https://homelandsecurity.iowa.gov/iowa-army-munitions-disposition-resources) ·
> [Illinois EPA](https://epa.illinois.gov/iowa-plant-updates.html) ·
> [Missouri DNR](https://dnr.mo.gov/iowa-lead-azide-detonation)

**Start here: the [status page](https://hefrock.github.io/konis/)** summarises EPA's results in
plain language and is updated every 30 minutes.

## At a glance (as of 27 December 2026)

EPA's testing results so far, in EPA's own terms:

- **Air:** air filters collected during the detonation at 39 locations were all **non-detect**
  for lead.
- **Soil away from buildings:** 57 of 61 locations are **below background** (4 are still
  pending).
- **Water:** all 85 samples taken the day of the detonation were non-detect. **Later samples
  had measurable lead in 21 cases** (up to 7.47 µg/L), and so did 5 samples taken **before**
  the detonation (up to 7.54 µg/L).
- **Homes:** EPA's summary by area lists a highest yard-soil value of **1,300 mg/kg** after the
  detonation, southwest 10-15 miles (the highest before was 199 mg/kg).
- **Real-time air monitors:** EPA has published no new readings since 27 November.

konis does not say what caused any value or whether any value is a health concern; that is for
EPA and the state health departments. The terms are explained [below](#what-the-terms-mean).

## Why this archive exists

Agencies publish updates on web pages and maps that show only the latest version. When a page
changes, the earlier version is usually gone. konis saves a copy each time the content changes,
so anyone can later check what was known, and when.

This has already mattered:
- the Army's public safety advisory for the detonation stopped loading on 28 November, and
  konis has the copy it saved on 25 November;
- EPA has since made two of its results maps private, and konis has the last public versions.

## What EPA has published

EPA has posted results in two places: on its response maps (archived by konis since
1 December) and in six summary documents on its response site (archived 26 December). Where
both cover the same samples, they agree.

- **Air filters** collected during the event: all 39 locations non-detect.
- **Soil** away from buildings: lead measured before and after the detonation at 61
  locations; 57 are marked "below background" and 4 post-detonation results are pending.
  EPA's soil document states its comparison level: "RML for Lead in soil is 200 mg/kg".
- **Water:**
  - all 85 results from samples taken on 25 November are non-detect;
  - **public water system intakes:** 40 results before the detonation, all non-detect. Of 108
    after, 8 (taken 26-30 November) had measured lead, 1.02-7.47 µg/L;
  - **lakes, rivers and creeks:** 37 results before the detonation, of which 5 (taken
    22-24 November) had measured lead, 1.01-7.54 µg/L. Of 191 after, 13 (all taken
    26 November) had measured lead, up to 6.36 µg/L.
- **Homes** (yard soil, tap water, indoor and outdoor dust), summarised by area. The highest
  yard-soil value is 1,300 mg/kg after the detonation (southwest 10-15 miles; 199 before).
  EPA notes that its averages and minimums use the reporting limit wherever a result was
  non-detect.

Every figure is copied with its page reference in
[`data/seed/epa_results_pdfs_20261226.csv`](data/seed/epa_results_pdfs_20261226.csv), and the
map data is in [`data/curated/epa_sampling_results.csv`](data/curated/epa_sampling_results.csv).
EPA has not published detection limits or background levels for every result, and versions of
its maps from before 1 December were not captured.

## What the terms mean

- **Non-detect:** the lab did not find lead above the smallest amount its test can measure (the
  *reporting limit*). It does not prove there was no lead at all.
- **Below background:** EPA's label for a soil result no higher than the lead normally found in
  local soil. EPA has not published the background levels it used.
- **RML (Removal Management Level):** a level EPA uses to help decide whether a cleanup may be
  needed. EPA states 200 mg/kg for lead in soil here.
- **Units:** mg/kg is milligrams of lead per kilogram of soil; µg/L is micrograms per litre of
  water; µg/ft² is micrograms per square foot of a wiped surface; µg/m³ is micrograms per cubic
  metre of air.

## Other things konis has found

- **Detonation time:** about 9:00 a.m. CST on 25 November, as the Army states. A public
  seismometer and microphone 37 km away recorded ground motion and the air-pressure wave at
  times consistent with it. Earlier Army advisories had announced the detonation for
  20 November at noon.
- **Real-time air monitors:** EPA's four "Xact" lead monitors reported mostly 0 and a few
  small values (the highest about 0.01 µg/m³; the short-term screening level on EPA's map is
  32 µg/m³). EPA has not published the monitors' detection limit, and it has published no new
  readings since 27 November at 7:21 a.m. CST without saying why.
- **The Army's forecast:** before the event, the Army modelled lead settling above EPA's
  floor-dust level (5 µg/ft²) over about 148 square miles, and above the window-sill level
  (100 µg/ft²) over about 27 square miles, in a band running south-west. This was a model, not
  a measurement.
- **Limits of the monitoring:** all four real-time monitors sat in a line in the direction the
  wind blew that day, so there is no "not downwind" monitor to compare against. The region's
  regular air-quality monitors measure dust, not lead.

Analysis write-ups: [`docs/results/`](docs/results/). What went wrong and what it taught:
[`docs/lessons.md`](docs/lessons.md).

## How long it runs

The rule, set in advance ([ADR 0003](docs/adr/0003-capture-schedule.md),
[ADR 0017](docs/adr/0017-capture-backstop-90-days.md)): every 30 minutes until there has been a
dry spell (three dry days at Burlington airport) followed by a gusty day, **and** EPA or the
Army has published soil and air lab results. Then once a day until collection ends on
**30 April 2027**. Collection drops to once a day by 23 February 2027 at the latest.

As of 27 December, both have happened: a dry spell then a gust (first on 10 December), and
EPA's soil and air results. Collection continues every 30 minutes until the owner confirms the
change to once a day.

## Using the data

- [`data/raw/`](data/raw/): every captured page, file and data layer, as received.
- [`data/curated/`](data/curated/): tidy tables rebuilt from the raw files (EPA sampling
  results, lead readings, air quality, weather, capture health). Every row says which raw file
  it came from.
- [`data/seed/`](data/seed/): the figures copied by hand from documents, each citing its source
  file and page.
- **Weekly releases** (`data-YYYY-MM-DD`, on the
  [releases page](https://github.com/Hefrock/konis/releases)) are fixed snapshots to cite.
- Documents too large for the repository are attached to the
  [`docs-archive`](https://github.com/Hefrock/konis/releases/tag/docs-archive) release.
- **Gaps:** two outages stopped captures, from 11 December 04:47 to 12 December 03:07 UTC and
  from 16 December 07:10 to 26 December 04:07 UTC. Airport weather and air-quality data for
  those windows were recovered from the publishers' own archives (marked as backfilled).
  Snapshots of official pages and EPA maps from those windows are missing.

## How the archive works

Every 30 minutes, konis checks official pages and documents from the EPA, the U.S. Army and
state agencies in Iowa, Illinois and Missouri (including the PDFs they link to), EPA's results
maps, regional air-quality monitors (AirNow) and airport weather.

A new copy is saved only when the visible text or links change. Each copy is stored as received,
with a fingerprint (a SHA-256 hash) that shows it has not been altered since; `konis verify`
re-checks every fingerprint. Three documented exceptions: regional air-quality files are
trimmed to the study area, anything that looks like a password or access key is blanked out,
and files too large for the repository are kept on a release page. Nothing is filled in or
smoothed: a gap stays a gap.

## What konis does not do

- It does not measure anything itself, and it does not estimate anyone's exposure or risk.
- It does not replace official results or advice. For health questions, contact
  [Iowa HHS](https://hhs.iowa.gov/health-prevention/environmental-health/lead-exposure-surveillance)
  or your state health department.

## License

Code: [MIT](LICENSE). konis's own tables, notes and reports: [CC BY 4.0](LICENSE-DATA.md).
The archived pages, documents and data files are copies of other organizations' publications
and stay under their publishers' terms; see [LICENSE-DATA.md](LICENSE-DATA.md).

## For developers

How the pipeline works, how to run it, and the rules it follows are in
[`CLAUDE.md`](CLAUDE.md). Design decisions are recorded in [`docs/adr/`](docs/adr/), sources in
[`docs/sources.md`](docs/sources.md), and progress in [`docs/PROGRESS.md`](docs/PROGRESS.md).
