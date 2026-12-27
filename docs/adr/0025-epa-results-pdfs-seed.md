# ADR 0025: Figures from EPA's results PDFs (seed)

Status: accepted (27 Dec 2026, owner request).

## Context

By 26 Dec 2026, EPA had posted six results PDFs on its response site, and the linked-document
harvester (ADR 0008) archived all six:
- Cassette Data;
- Community Property Data;
- Non-Structure Soil Data;
- Public Water System Data;
- Summary of EPA Residential Sampling Results;
- Surface Water Data.

A cross-check against the archived ArcGIS layers (ADR 0019-0021):
- **Air filters:** the same 39 locations, all non-detect.
- **Soil:** 114 of 122 location/pre-post pairs match value for value. The layer's "U"/"UJ"
  values are the PDF's "ND". The PDF also has 4 locations missing from the layer's results
  table.
- **Water:** all 25 Nov results are non-detect in both. The PDFs add samples from 26-30 Nov
  with measured values, and pre-detonation surface-water samples (22-24 Nov) that also had
  measured values.
- **Residential:** the summary has no layer counterpart.
- **EPA's own inconsistencies:** the cassette PDF header says 61 records and lists 60. Three
  surface-water rows are labelled "DO NOT RELEASE" in the published PDF.

## Decision

1. **Seed file.** Selected figures are copied by hand into
   `data/seed/epa_results_pdfs_20261226.csv` (K3). Each row cites the source URL, the archived
   raw file, its sha256 and the page. The figures were verified against `pdftotext` output.
2. **Wording.** The README and the status page ("From EPA's results documents") show these
   figures in EPA's own terms:
   - pre and post are kept separate;
   - "measured" means reported as a value, not "ND";
   - EPA's footnote that the residential summary uses reporting limits for non-detects is
     repeated.
3. **No interpretation (K6).** konis does not attribute any value to the detonation and does not
   judge health significance. The only comparison level shown is the one EPA states in the soil
   document (RML 200 mg/kg). No water comparison level is given, because the documents give
   none.
4. **Not repeated.** The "DO NOT RELEASE" location label is not repeated in the README or on
   the page. The rows stay in the archived PDF as published.

## Consequences

- A future parser can turn all six PDFs into a curated table. The seed stays as the audited
  record of what was copied, and when.
- If EPA posts revised PDFs, the harvester archives them. The seed is not edited; a new dated
  seed file is added.
