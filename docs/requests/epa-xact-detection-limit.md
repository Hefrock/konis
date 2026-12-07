# Draft request: EPA Region 7, IAAAP monitoring and sampling results

Status: draft for the owner to send (updated 7 Dec 2026). No automated process sends it.

Suggested channel: the contact listed on EPA's response site
(https://response.epa.gov/site/site_profile.aspx?site_id=17211), or EPA Region 7 public
information. Record the date sent and any reply in `docs/BLOCKERS.md`.

Facts behind the questions. These are from konis's archive, for the sender, and are not part of
the message.
- **Xact real-time monitors:** no new readings since 27 Nov 13:21 UTC (7:21 a.m. CST). Earlier
  gaps of 9.8 h and 15.7 h on 26-27 Nov.
  - The highest reported value is 0.0102 µg/m³.
  - The viewer shows one decimal place.
  - All four stations lie 232-235° from the site, 6-44 km away.
- **Sampling layers**, archived since 1 Dec 05:37 UTC (`data/curated/epa_sampling_results.csv`):
  - `Air_Cassette_Sample_Results`: 39 locations, all "NON DETECT" (field
    `During_Event_Sample_Result`; no units or limit on the layer).
  - `IAAAP_Water_Sampling_Locations`: 69 locations; 64 "NON DETECT" (units "ug/L") and 5
    "Pending Sampling on 11/28/26".
  - `Non_Structures_Soils_Locations`: 61 locations; 57 with result available and "below
    background", 4 pending. No numeric result or background value on the layer.
  - `IAAAP_Soil_Sampling_Location`: 66 soil submissions, with time and location only.
- **Not yet in the public web map.** None of these four layers is in the web map behind the
  public viewer (`55521a18…`), which still shows only the Xact and air-station layers. The
  viewer has unpublished "Sample Viewer v2-v4" pages.
- **Army figure.** The Army's 24 Nov advisory cites 0.18 µg/m³ as an "air sampling method
  detection limit".

---

Subject: Questions about the IAAAP sampling results and real-time air data

Hello,

I maintain an independent, public archive of the information EPA has published about the
25 November 2026 lead azide detonation at the Iowa Army Ammunition Plant. Thank you for posting
the air-filter, water and soil results on your response maps. To describe them accurately,
could you clarify the following?

**Interpreting the results**
1. **Air filters.** What is the detection or reporting limit for lead in the air-filter
   (cassette) results reported as "NON DETECT"? Please give it in µg/m³ if possible, with the
   sampling period it applies to. Is it the 0.18 µg/m³ figure cited in the Army's 24 November
   advisory?
2. **Water.** What is the reporting limit, in µg/L, behind the "NON DETECT" water results?
3. **Soil.** For soil marked "below background":
   - what background level was used, and how was it set (for example, from the pre-detonation
     baseline samples)?
   - will the measured soil concentrations be published?
4. **Status.** Are these results preliminary, or validated? May they be revised?

**What is still to come**
5. When do you expect to publish:
   - the pending water samples (listed as "Pending Sampling on 11/28/26") and the 4 pending
     soil locations?
   - results from the dust-wipe or structure sampling described in the project's QAPP?
6. Will the results be added to the public viewer or offered as a download? Currently they
   appear on map layers that are not yet in the viewer's web map. The water-results layer
   (`IAAAP_Water_Sampling_Locations`) stopped being public on 4 December; where are water
   results published now?
7. For the soil results table (`Non_Structures_Soils_Table2`), what do the qualifiers D, U and
   UJ mean, and is a "U" result the reporting limit?

**Real-time air monitoring (Xact)**
8. Is Xact monitoring still running? The public layer has shown no new readings since
   27 November at about 13:21 UTC (7:21 a.m. CST). If monitoring has ended, on what date did
   it end?
9. What is the detection limit for lead in the Xact readings? Does a value of 0 mean "below the
   detection limit"?
10. What averaging interval does each Xact reading represent? Does `Mon_Date_Time` (UTC) mark
   the start or the end of that interval?

The viewer displays Xact concentrations to one decimal place, so readings such as 0.01 µg/m³
appear as 0.0. The detection limits would help readers interpret both the "NON DETECT" labels
and those small values correctly.

Thank you,
[name]
