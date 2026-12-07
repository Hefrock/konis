# ADR 0021: EPA layer changes found 7 Dec 2026

Status: accepted (7 Dec 2026). Source and capture changes only; no analysis definition changes.

## What changed at EPA

- **Water results went private.** `IAAAP_Water_Sampling_Locations` (ADR 0019) has answered
  "Token Required" (ArcGIS error 499) on every fetch since 4 Dec 2026 22:07 UTC. The last
  archived copy is from 4 Dec 21:37 UTC.
  - konis did not work around this (K7).
  - The capture-failure alert (#36) opened as designed.
- **New public layers.**
  - `Water_Sampling_Locations/0`: 77 locations, with no result fields.
  - `Non_Structures_Soils_Table2/0`: a table of 117 lead results in mg/kg, last edited
    2 Dec 02:06 UTC. Each row gives the sample ID, the published `Result` and `Units`, a
    laboratory `Qualifier` (D, U or UJ, not defined on the layer), pre/post detonation and a
    date.
- **Timestamp noise.** The Xact layer's `editingInfo.lastEditDate` alternated between two
  values while nothing changed, which stored empty deltas.

## Decision

1. **Add sources.** `epa_water_locations` and `epa_soil_results` become `arcgis_layer`
   sources. The fetcher handles tables (no geometry).
2. **Retire the water layer.** `epa_water_sampling` gets a dated `retired` reason (ADR 0018),
   and the block is logged in `docs/BLOCKERS.md`. Its archived copies remain, and the results
   table keeps its last published rows.
3. **Classify blocks correctly.** ArcGIS errors 498/499 (token required or invalid) are now
   recorded as `blocked`, not `error`.
4. **Ignore the flipping timestamp.** The change check for ArcGIS deltas ignores
   `editingInfo.lastEditDate`. The stored bytes still include it.
5. **Extend the results table.** `epa_sampling_results.csv` (parser `sampling/2`) adds
   `soil_result` and `water_location` rows, with new columns `sample_id`, `analyte`,
   `result_value`, `qualifier`, `matrix`, `pre_post_detonation` and `sample_date_published`.

## How the soil results may be used (K6)

- Values are kept exactly as published, with their qualifier. A "U"-type qualifier usually
  marks a reporting limit, not a measured amount. EPA has not defined the codes on the layer,
  so konis does not convert, average or compare these numbers.
- The status page shows counts by pre/post and qualifier only.
- Any comparison of the results needs EPA's definitions first: the qualifiers, the reporting
  limits and the background level. Those are in the EPA request.
