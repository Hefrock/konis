import json

from konis import site


def test_build_page(tmp_path):
    c = tmp_path / "data/curated"
    c.mkdir(parents=True)
    hdr = ("station_id,observed_at_utc,value_reported,reported_zero,latitude,longitude,"
           "superseded_at_utc,removed_at_utc\n")
    (c / "xact_lead.csv").write_text(
        hdr + "AS01,2026-11-25T15:00:00+00:00,0.0,true,40.77,-91.32,,\n"
        "AS01,2026-11-25T16:00:00+00:00,0.002,false,40.77,-91.32,,\n"
        "AS01,2026-11-25T17:00:00+00:00,9.9,false,40.77,-91.32,2026-11-26,\n")  # superseded
    (c / "ingestion_health.csv").write_text(
        "date_utc,source_id,runs,runs_ok,runs_failed,last_failure_detail\n"
        "2026-11-27,a,3,2,1,HTTP 404\n2026-11-27,b,3,3,0,\n")
    d = tmp_path / "data/raw/linked_docs/2026-11-27"
    d.mkdir(parents=True)
    (d / "x.manifest.json").write_text(json.dumps({
        "file": "x.pdf", "url": "https://response.epa.gov/files/My%20Plan.pdf",
        "fetched_at_utc": "2026-11-27T10:00:00+00:00", "external": {"asset_name": "abc__x.pdf"}}))
    (tmp_path / "data/raw/linked_docs/_latest.json").write_text(json.dumps(
        {"k": {"fetched_at_utc": "2026-11-27T10:00:00+00:00"}}))
    html = site.build(tmp_path / "site", tmp_path).read_text()
    assert "AS01" in html and "2 readings" in html and "1 above zero" in html  # superseded dropped
    assert "My Plan.pdf" in html and "releases/download/docs-archive/abc__x.pdf" in html
    assert "HTTP 404" in html and "Unofficial and independent" in html
    assert "<script" not in html


def test_xact_notice_only_when_layer_checked_but_stale():
    from datetime import UTC, datetime

    obs = datetime(2026, 11, 27, 13, 21, tzinfo=UTC)
    stale = site.xact_notice(obs, "2026-11-28T03:49:17+00:00")
    assert "No new readings from EPA since 27 Nov 13:21 UTC" in stale
    assert "7:21 AM CST" in stale and "14 hours" in stale
    assert site.xact_notice(obs, "2026-11-27T15:00:00+00:00") == ""   # under 6 h
    assert site.xact_notice(obs, None) == ""                          # never checked
    assert site.xact_notice(None, "2026-11-28T03:49:17+00:00") == ""


def test_last_ok_check_ignores_failures(tmp_path):
    d = tmp_path / "2026-11-28"
    d.mkdir()
    (d / "r.jsonl").write_text(
        json.dumps({"source_id": "epa_xact_metals", "status": "unchanged",
                    "fetched_at_utc": "2026-11-28T01:00:00+00:00"}) + "\n" +
        json.dumps({"source_id": "epa_xact_metals", "status": "error",
                    "fetched_at_utc": "2026-11-28T02:00:00+00:00"}) + "\n")
    assert site.last_ok_check(tmp_path, "epa_xact_metals") == "2026-11-28T01:00:00+00:00"


def test_gone_pages_lists_retired_source_with_last_copy(tmp_path):
    import json

    from konis.site import gone_pages
    d = tmp_path / "data/raw/army_article_297039/2026-11-28"
    d.mkdir(parents=True)
    (d / "page__x.manifest.json").write_text(json.dumps(
        {"file": "page__x.html", "fetched_at_utc": "2026-11-28T17:45:44+00:00"}))
    g = gone_pages(tmp_path / "data/raw")
    assert len(g) == 1 and g[0]["fetched_at_utc"].startswith("2026-11-28T17:45")
    assert g[0]["archived"].endswith("data/raw/army_article_297039/2026-11-28/page__x.html")


def test_lab_results_counts_current_rows_by_label(tmp_path):
    from konis.site import lab_results
    p = tmp_path / "epa_sampling_results.csv"
    p.write_text(
        "medium,result_text,below_background,superseded_at_utc,removed_at_utc,"
        "first_seen_fetched_at_utc\n"
        "water,NON DETECT,,,,2026-12-01T05:37:00+00:00\n"
        "water,Pending,,2026-12-02T00:00:00+00:00,,2026-12-01T05:37:00+00:00\n"
        "water,NON DETECT,,,,2026-12-02T00:00:00+00:00\n"
        "soil_nonstructure,,Yes,,,2026-12-01T05:38:00+00:00\n"
        "soil_nonstructure,,Pending,,,2026-12-01T05:38:00+00:00\n")
    out = {x["label"]: x for x in lab_results(tmp_path)}
    assert out["Water"]["counts"] == [("NON DETECT", 2)] and out["Water"]["n"] == 2
    assert dict(out["Soil, away from buildings"]["counts"]) == {"below background": 1,
                                                                "pending": 1}


def test_pdf_results_reads_seed_in_label_order(tmp_path):
    from konis.site import pdf_results
    d = tmp_path / "data/seed"
    d.mkdir(parents=True)
    (d / "epa_results_pdfs_20261226.csv").write_text(
        "quantity,value,units,detail,source_url,raw_file,raw_sha256,page,transcribed_by,"
        "transcribed_utc,note\n"
        "pws_post_max,7.47,ug/L,x,u,linked_docs/a.pdf,s,1,k,2026-12-27,\n"
        "air_filter_locations_all_nd,39,locations,x,u,linked_docs/b.pdf,s,1,k,2026-12-27,\n"
        "not_shown,1,x,x,u,f,s,1,k,2026-12-27,\n")
    out = pdf_results(tmp_path)
    assert [x["quantity"] for x in out] == ["air_filter_locations_all_nd", "pws_post_max"]


def test_glance_cards_use_epa_labels_and_seed(tmp_path):
    from konis.site import MEDIUM_LABELS, glance
    d = tmp_path / "data/seed"
    d.mkdir(parents=True)
    hdr = ("quantity,value,units,detail,source_url,raw_file,raw_sha256,page,transcribed_by,"
           "transcribed_utc,note\n")
    rows = {"water_25nov_all_nd": 85, "pws_post_detected": 8, "sw_post_detected": 13,
            "pws_post_max": 7.47, "sw_pre_detected": 5, "sw_pre_max": 7.54,
            "res_soil_max_post_sw_10_15mi": 1300, "soil_rml_stated": 200}
    (d / "epa_results_pdfs_20261226.csv").write_text(
        hdr + "".join(f"{k},{v},u,x,u,f,s,1,k,2026-12-27,\n" for k, v in rows.items()))
    labs = [{"label": MEDIUM_LABELS["air_filter"], "n": 39, "counts": [("NON DETECT", 39)]},
            {"label": MEDIUM_LABELS["soil_nonstructure"], "n": 61,
             "counts": [("below background", 57), ("pending", 4)]}]
    cards = {c["title"]: c for c in glance(labs, tmp_path)}
    assert cards["Air filters during the event"]["big"] == "all non-detect"
    assert cards["Soil away from buildings"]["big"] == "57 of 61 below background"
    assert "Later: 21 measured, up to 7.47" in cards["Water"]["small"]
    assert cards["Homes (EPA summary by area)"]["big"] == "highest yard soil 1,300 mg/kg"
