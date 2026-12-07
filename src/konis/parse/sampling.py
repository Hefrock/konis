"""EPA post-event sampling results (ADR 0019/0020): four ArcGIS layers -> one curated table.

Rebuilt from data/raw/<source>/ only (K3), for the four sources added in ADR 0019. Captures are
replayed in fetch order with the same revision rules as the Xact table (ADR 0006):

- a feature seen for the first time becomes revision 0;
- a feature whose published attributes or location change gets a new revision row, and the
  previous row records `superseded_at_utc`;
- a feature missing from a later *full* snapshot gets `removed_at_utc` (deltas only add).

Results are kept exactly as EPA published them, as text. "NON DETECT" is not a number and
says nothing about the detection limit; "below background" is EPA's label, and the
background value is not on the layer (K6). Numeric soil results (`epa_soil_results`) keep the
published value, units and lab qualifier; nothing is compared with any standard here.
`attributes_json` keeps every published field.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import polars as pl

PARSER_VERSION = "sampling/2"

# source_id -> (medium, location field, result-text field, sample-time field)
LAYERS = {
    "epa_air_cassette_results": ("air_filter", "Sample_Location", "During_Event_Sample_Result",
                                 None),
    "epa_water_sampling": ("water", "External_Sample_Number", "Results_Text", "Date_Collected"),
    "epa_soil_sampling": ("soil_submission", None, None, "Sample_Start_Date_Time"),
    "epa_soil_nonstructure": ("soil_nonstructure", "Location_ID", None, None),
    # ADR 0021: measured soil results (one row per sample and analyte) and the replacement
    # water-location layer (locations only).
    "epa_soil_results": ("soil_result", "Location_ID", None, None),
    "epa_water_locations": ("water_location", "Location_ID", None, None),
}

SCHEMA = {
    "source_id": pl.Utf8, "medium": pl.Utf8, "location_id": pl.Utf8,
    "result_text": pl.Utf8, "result_units": pl.Utf8,
    "result_available": pl.Utf8, "below_background": pl.Utf8,
    "sample_id": pl.Utf8, "analyte": pl.Utf8, "result_value": pl.Float64,
    "qualifier": pl.Utf8, "matrix": pl.Utf8, "pre_post_detonation": pl.Utf8,
    "sample_date_published": pl.Utf8,
    "sample_time_utc": pl.Utf8, "latitude": pl.Float64, "longitude": pl.Float64,
    "feature_id": pl.Utf8, "revision": pl.Int64,
    "first_seen_fetched_at_utc": pl.Utf8, "superseded_at_utc": pl.Utf8,
    "removed_at_utc": pl.Utf8, "attributes_json": pl.Utf8,
    "tier": pl.Utf8, "raw_sha256": pl.Utf8, "raw_file": pl.Utf8, "parser_version": pl.Utf8,
}


def _iso(ms) -> str | None:
    if ms is None:
        return None
    return datetime.fromtimestamp(ms / 1000, tz=UTC).isoformat()


def _captures(raw_root: Path, source_id: str):
    mans = []
    for m in (raw_root / source_id).glob("*/*.manifest.json"):
        man = json.loads(m.read_text())
        mans.append((man["fetched_at_utc"], man["file"], m, man))
    for _, _, m, man in sorted(mans, key=lambda t: (t[0], t[1])):
        path = m.parent / man["file"]
        doc = json.loads(path.read_text())
        yield man, doc.get("mode") or man.get("mode"), doc, path


def _oid_field(doc: dict, known: str | None) -> str | None:
    for f in doc.get("fields") or []:
        if f.get("type") == "esriFieldTypeOID":
            return f["name"]
    return known


def _source_rows(raw_root: Path, source_id: str) -> list[dict]:
    medium, loc_f, res_f, time_f = LAYERS[source_id]
    rows: list[dict] = []
    current: dict[str, tuple[str, int]] = {}
    revisions: dict[str, int] = {}
    oid_f = None
    for man, mode, doc, path in _captures(raw_root, source_id):
        oid_f = _oid_field(doc, oid_f)
        fetched = man["fetched_at_utc"]
        seen: set[str] = set()
        for f in doc.get("features", []):
            a, g = f.get("attributes", {}), f.get("geometry") or {}
            gid = a.get("GlobalID") or a.get("globalid") or f"oid:{a.get(oid_f)}"
            seen.add(gid)
            h = hashlib.sha256(json.dumps([a, g], sort_keys=True).encode()).hexdigest()
            if gid in current and current[gid][0] == h:
                continue
            if gid in current:
                rows[current[gid][1]]["superseded_at_utc"] = fetched
            rev = revisions.get(gid, -1) + 1
            revisions[gid] = rev
            lat = a.get("Latitude", a.get("Lat", g.get("y")))
            lon = a.get("Longitude", a.get("Long", g.get("x")))
            rows.append({
                "source_id": source_id, "medium": medium,
                "location_id": a.get(loc_f) if loc_f else None,
                "result_text": a.get(res_f) if res_f else None,
                "result_units": a.get("Result_Units", a.get("Units")),
                "result_available": a.get("Result_Available"),
                "below_background": a.get("Below_Background"),
                "sample_id": a.get("Sample_ID"), "analyte": a.get("Analyte"),
                "result_value": a.get("Result") if isinstance(a.get("Result"), (int, float))
                else None,
                "qualifier": a.get("Qualifier"), "matrix": a.get("Matrix"),
                "pre_post_detonation": a.get("Pre_Post_Detonation"),
                "sample_date_published": a.get("Date") if isinstance(a.get("Date"), str)
                else None,
                "sample_time_utc": _iso(a.get(time_f)) if time_f else None,
                "latitude": lat, "longitude": lon,
                "feature_id": gid, "revision": rev,
                "first_seen_fetched_at_utc": fetched,
                "superseded_at_utc": None, "removed_at_utc": None,
                "attributes_json": json.dumps(a, sort_keys=True, ensure_ascii=False),
                "tier": man.get("tier", "T1"), "raw_sha256": man["sha256"],
                "raw_file": str(path.relative_to(raw_root)), "parser_version": PARSER_VERSION,
            })
            current[gid] = (h, len(rows) - 1)
        if mode == "full":
            for gid in [x for x in current if x not in seen]:
                rows[current[gid][1]]["removed_at_utc"] = fetched
                del current[gid]
    return rows


def build(raw_root: Path = Path("data/raw")) -> pl.DataFrame:
    rows = [r for s in LAYERS for r in _source_rows(raw_root, s)]
    df = pl.DataFrame(rows, schema=SCHEMA) if rows else pl.DataFrame(schema=SCHEMA)
    return df.sort(["medium", "location_id", "feature_id", "revision"], nulls_last=True)


def write(df: pl.DataFrame, out: Path = Path("data/curated/epa_sampling_results.csv")) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(out)
    return out


def current(df: pl.DataFrame) -> pl.DataFrame:
    return df.filter(pl.col("superseded_at_utc").is_null() & pl.col("removed_at_utc").is_null())


def summary(df: pl.DataFrame) -> list[dict]:
    """Current results per medium, counted by EPA's published labels (no interpretation)."""
    out = []
    cur = current(df)
    for medium in ("air_filter", "water", "soil_nonstructure", "soil_submission"):
        sub = cur.filter(pl.col("medium") == medium)
        if sub.is_empty():
            continue
        if medium == "soil_nonstructure":
            labels = [f"result available: {r}, below background: {b}" for r, b in
                      zip(sub["result_available"], sub["below_background"], strict=True)]
        elif medium == "soil_submission":
            labels = ["submitted (no result on this layer)"] * sub.height
        else:
            labels = [str(x) for x in sub["result_text"]]
        counts: dict[str, int] = {}
        for lab in labels:
            counts[lab] = counts.get(lab, 0) + 1
        out.append({"medium": medium, "n": sub.height,
                    "counts": sorted(counts.items(), key=lambda kv: -kv[1]),
                    "first_seen": sub["first_seen_fetched_at_utc"].min(),
                    "raw_sha256": sorted(set(sub["raw_sha256"]))})
    return out
