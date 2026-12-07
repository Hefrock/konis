import json
from pathlib import Path

import pytest

from konis.parse import sampling

RAW = Path(__file__).resolve().parents[1] / "data/raw"


def _put(root, source, day, name, mode, feats, fetched, oid="OBJECTID"):
    d = root / source / day
    d.mkdir(parents=True, exist_ok=True)
    doc = {"mode": mode, "fields": [{"name": oid, "type": "esriFieldTypeOID"}],
           "features": [{"attributes": a, "geometry": None} for a in feats]}
    (d / f"{name}.json").write_text(json.dumps(doc))
    (d / f"{name}.manifest.json").write_text(json.dumps(
        {"file": f"{name}.json", "fetched_at_utc": fetched, "sha256": name, "tier": "T1"}))


def test_revision_and_removal_rules(tmp_path):
    s = "epa_water_sampling"
    a = {"RN": 1, "External_Sample_Number": "SW-1", "Results_Text": "Pending", "Latitude": 40.0,
         "Longitude": -91.0}
    b = {"RN": 2, "External_Sample_Number": "SW-2", "Results_Text": "NON DETECT",
         "Latitude": 40.1, "Longitude": -91.1}
    _put(tmp_path, s, "2026-12-01", "f1", "full", [a, b], "2026-12-01T05:00:00+00:00", oid="RN")
    _put(tmp_path, s, "2026-12-02", "f2", "full", [{**a, "Results_Text": "NON DETECT"}],
         "2026-12-02T05:00:00+00:00", oid="RN")
    df = sampling.build(tmp_path)
    sw1 = df.filter(df["location_id"] == "SW-1").sort("revision")
    assert sw1["result_text"].to_list() == ["Pending", "NON DETECT"]
    assert sw1["superseded_at_utc"][0] == "2026-12-02T05:00:00+00:00"
    sw2 = df.filter(df["location_id"] == "SW-2")
    assert sw2["removed_at_utc"][0] == "2026-12-02T05:00:00+00:00"
    assert sampling.current(df).height == 1


def test_golden_counts_from_real_capture_of_1_dec():
    """Real raw captures of 1 Dec 2026 05:37 UTC (ADR 0019 table); labels kept verbatim."""
    first = {s: sorted((RAW / s).glob("2026-12-01/full__20261201T05*.json"))
             for s in ("epa_air_cassette_results", "epa_water_sampling", "epa_soil_sampling",
                       "epa_soil_nonstructure")}
    if not all(first.values()):
        pytest.skip("real captures not present")
    tmp = sampling.build(RAW)
    cut = tmp.filter(tmp["first_seen_fetched_at_utc"] < "2026-12-01T06:00")
    by = {(r["medium"], r["result_text"] or r["below_background"] or "submitted"): 0
          for r in cut.iter_rows(named=True)}
    for r in cut.iter_rows(named=True):
        by[(r["medium"], r["result_text"] or r["below_background"] or "submitted")] += 1
    assert by[("air_filter", "NON DETECT")] == 39
    assert by[("water", "NON DETECT")] == 64
    assert by[("water", "Pending Sampling on 11/28/26")] == 5
    assert by[("soil_nonstructure", "Yes")] == 57
    assert by[("soil_nonstructure", "Pending")] == 4
    assert by[("soil_submission", "submitted")] == 66
