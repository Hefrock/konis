# ADR 0020: Curated EPA sampling-results table

Status: accepted (1 Dec 2026).

## Decision

`konis parse` builds `data/curated/epa_sampling_results.csv` (`src/konis/parse/sampling.py`,
parser `sampling/1`) from the four layers added in ADR 0019:

- **Rows.** One row per layer feature and revision, with a `medium` of `air_filter`, `water`,
  `soil_nonstructure` or `soil_submission`.
- **Revisions.** The rules are the same as the Xact table (ADR 0006):
  - a feature whose published attributes or location change gets a new revision row;
  - the earlier row records `superseded_at_utc`;
  - a feature missing from a later full snapshot gets `removed_at_utc`.
- **Columns.**
  - Results are kept as published text: `result_text`, `result_units`, `result_available`
    and `below_background`.
  - Sample times are converted to UTC.
  - `attributes_json` keeps every published field.
  - Full provenance (K4).
- **Interpretation (K6).**
  - "NON DETECT" is not converted to a number or a zero, and no detection limit is assumed.
  - "Below background" is EPA's label, and the background level is not on the layer.
- **Status page.** The page shows current rows counted by EPA's labels, per medium, with the
  same two caveats.

## Consequences

- When EPA updates a pending result, the change shows up as a new revision, with the old
  "pending" row kept.
- Comparing these results with health standards needs detection limits and background values
  that EPA has not published on the layers. That is a question for EPA
  (`docs/requests/epa-xact-detection-limit.md`), not something konis estimates.
