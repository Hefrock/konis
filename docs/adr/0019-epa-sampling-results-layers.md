# ADR 0019: Capture EPA's post-event sampling-result layers

Status: accepted (1 Dec 2026). New sources only; no change to any analysis definition.

## Context

On 30 Nov 2026 the Missouri DNR page (archived by konis) changed. It now says EPA is "adding the
locations and results to the Iowa Army Ammunition Plant Response Sampling and Monitoring
Locations Map". It also says initial lab results show no lead elevation in drinking-water
source waters, and no detections in 26 recreational water samples.

The web map konis watches (`55521a18…`) still lists only the Xact and air-station layers.
EPA's public ArcGIS account, however, already serves four IAAAP result layers that konis was
not capturing. On 1 Dec 2026 they held:

| Layer | Features | Last data edit (UTC) | Values as published |
|---|---|---|---|
| `Air_Cassette_Sample_Results` | 39 | 30 Nov 02:17 | all "NON DETECT" |
| `IAAAP_Water_Sampling_Locations` | 69 | 29 Nov 01:13 | 64 "NON DETECT" (µg/L), 5 "Pending Sampling on 11/28/26" |
| `IAAAP_Soil_Sampling_Location` | 66 | 25 Nov 20:01 | submission points and times only |
| `Non_Structures_Soils_Locations` | 61 | 30 Nov 18:02 | 57 result available and below background; 4 pending |

## Decision

Add the four layers as `arcgis_layer` sources. They use the same fetcher, paging, count check
(K2) and raw storage as `epa_air_stations`. They are captured every run from this ADR's merge
onward.

Earlier states of these layers were never captured. That gap stays a gap (K6), and the
1 Dec snapshot above is recorded here only to locate the sources, not as data.

## Consequences

- The results most relevant to ADR 0003's stopping rule are now archived.
- Whether these layers satisfy condition 3 ("EPA/Army have published post-event soil and air
  laboratory results") is the owner's call, to be recorded in `docs/PROGRESS.md`.
- Curated tables and README statements about these results wait until they exist in `data/raw/`
  (K3), and they keep EPA's own wording: "NON DETECT" is reported as such, with no detection
  limit assumed (K6).
- Lesson: watching only the published web map missed result layers that EPA served before
  adding them to the map. A periodic check of the account's service list is worth considering.
