"""Static public status page (ADR 0016): `konis site build --out site`.

Reads only curated tables, seed files and raw manifests (K3); writes one self-contained HTML
file. No interpretation beyond what the README and ADRs already state.
"""

from __future__ import annotations

import csv
import html
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

REPO = "https://github.com/Hefrock/konis"
BLOB = f"{REPO}/blob/main"
HOST_LABELS = {"d34w7g4gy10iej.cloudfront.net": "Illinois EPA document server",
               "response.epa.gov": "EPA response site", "www.gsa.gov": "GSA"}


def _rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s)


def _e(s) -> str:
    return html.escape(str(s))


# ----------------------------------------------------------------------------- data

def xact(curated: Path) -> dict[str, list[dict]]:
    from konis.geo import haversine_km
    origin = (40.80903, -91.26903)
    out: dict[str, list[dict]] = {}
    for r in _rows(curated / "xact_lead.csv"):
        if r["superseded_at_utc"] or r["removed_at_utc"]:
            continue
        out.setdefault(r["station_id"], []).append({
            "t": _ts(r["observed_at_utc"]), "v": float(r["value_reported"]),
            "zero": r["reported_zero"] == "true",
            "km": haversine_km(*origin, float(r["latitude"]), float(r["longitude"]))})
    for v in out.values():
        v.sort(key=lambda r: r["t"])
    return dict(sorted(out.items(), key=lambda kv: kv[1][0]["km"]))


def health(curated: Path) -> tuple[str | None, list[dict]]:
    rows = _rows(curated / "ingestion_health.csv")
    if not rows:
        return None, []
    last_day = max(r["date_utc"] for r in rows)
    today = [r for r in rows if r["date_utc"] == last_day]
    return last_day, sorted(today, key=lambda r: (int(r["runs_failed"]) == 0, r["source_id"]))


def latest_capture(raw: Path) -> str | None:
    best = None
    for f in raw.glob("*/_latest.json"):
        for v in json.loads(f.read_text()).values():
            t = v.get("fetched_at_utc") or (v.get("state") or {}).get("last_checked_utc")
            if t and (best is None or t > best):
                best = t
    return best


def last_ok_check(logs: Path, source_id: str) -> str | None:
    """Latest time the source was fetched successfully (stored or unchanged)."""
    best = None
    for f in logs.glob("*/*.jsonl"):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("source_id") == source_id and r.get("status") in ("stored", "unchanged"):
                t = r.get("fetched_at_utc")
                if t and (best is None or t > best):
                    best = t
    return best


STALE_HOURS = 6


def xact_notice(latest_obs: datetime | None, last_check: str | None) -> str:
    """Plain statement when EPA's layer is reachable but has no new readings (ADR 0016)."""
    if latest_obs is None or last_check is None:
        return ""
    checked = _ts(last_check)
    gap_h = (checked - latest_obs).total_seconds() / 3600
    if gap_h < STALE_HOURS:
        return ""
    central = latest_obs.astimezone(__import__("zoneinfo").ZoneInfo("America/Chicago"))
    return ('<div class="note"><b>No new readings from EPA since '
            f'{latest_obs:%d %b %H:%M} UTC ({central:%-I:%M %p} CST {central:%d %b}).</b> '
            f'konis last checked EPA\'s layer successfully at {checked:%d %b %H:%M} UTC '
            f'({gap_h:.0f} hours later) and found nothing newer. This means EPA has not '
            'published more readings; it does not say why, or what the monitors are measuring '
            'now.</div>')


def documents(raw: Path) -> list[dict]:
    docs: dict[str, dict] = {}
    for m in (raw / "linked_docs").glob("*/*.manifest.json"):
        man = json.loads(m.read_text())
        url = man.get("url", "")
        prev = docs.get(url)
        if prev is None or man["fetched_at_utc"] > prev["fetched_at_utc"]:
            ext = (man.get("external") or {}).get("asset_name")
            archived = (f"{REPO}/releases/download/docs-archive/{ext}" if ext else
                        f"{BLOB}/{m.parent.relative_to(raw.parent.parent)}/{man['file']}")
            docs[url] = {"url": url, "fetched_at_utc": man["fetched_at_utc"],
                         "publisher": HOST_LABELS.get(urlparse(url).hostname or "", urlparse(url).hostname or ""), "archived": archived,
                         "name": unquote(url.rsplit("/", 1)[-1]).replace("_", " ")}
    return sorted(docs.values(), key=lambda d: d["fetched_at_utc"], reverse=True)


MEDIUM_LABELS = {"air_filter": "Air filters (during the event)", "water": "Water",
                 "soil_nonstructure": "Soil, away from buildings",
                 "soil_submission": "Soil samples submitted",
                 "soil_result": "Soil lab results, lead (mg/kg)",
                 "water_location": "Water sampling locations"}


def lab_results(curated: Path) -> list[dict]:
    """Current EPA sampling results per medium, counted by EPA's own labels (ADR 0020)."""
    rows = [r for r in _rows(curated / "epa_sampling_results.csv")
            if not r["superseded_at_utc"] and not r["removed_at_utc"]]
    out = []
    for medium, label in MEDIUM_LABELS.items():
        sub = [r for r in rows if r["medium"] == medium]
        if not sub:
            continue
        counts: dict[str, int] = {}
        for r in sub:
            if medium == "soil_nonstructure":
                k = ("below background" if r["below_background"] == "Yes" else
                     "pending" if r["below_background"] == "Pending" else
                     f'below background: {r["below_background"]}')
            elif medium == "soil_submission":
                k = "no result on this layer"
            elif medium == "water_location":
                k = "location only, no result on this layer"
            elif medium == "soil_result":
                k = (f'{r.get("pre_post_detonation") or "?"}-detonation, qualifier '
                     f'{r.get("qualifier") or "none"}')
            else:
                k = r["result_text"] or "(blank)"
            counts[k] = counts.get(k, 0) + 1
        out.append({"label": label, "n": len(sub),
                    "counts": sorted(counts.items(), key=lambda kv: -kv[1]),
                    "updated": max(r["first_seen_fetched_at_utc"] for r in sub)})
    return out


PDF_LABELS = {  # seed quantity -> plain label (ADR 0025); rows not listed are not shown
    "air_filter_locations_all_nd": "Air filters: locations, all non-detect",
    "water_25nov_all_nd": "Water sampled 25 Nov: results, all non-detect",
    "pws_pre_records": "Public water intakes before the detonation: results (all non-detect)",
    "pws_post_detected": "Public water intakes after: results measured (26-30 Nov)",
    "pws_post_max": "Public water intakes after: highest",
    "sw_pre_detected": "Lakes and rivers before the detonation: results measured (22-24 Nov)",
    "sw_pre_max": "Lakes and rivers before: highest",
    "sw_post_detected": "Lakes and rivers after: results measured (26 Nov)",
    "sw_post_max": "Lakes and rivers after: highest",
    "soil_rml_stated": "Soil comparison level stated by EPA (RML)",
    "res_soil_max_post_sw_10_15mi": "Home yard soil, southwest 10-15 miles: highest after",
    "soil_post_results_pending": "Soil away from buildings: results still pending",
}


def pdf_results(root: Path) -> list[dict]:
    """Figures copied from EPA's results documents (data/seed, with file, sha256, page)."""
    rows = {r["quantity"]: r for r in _rows(root / "data/seed/epa_results_pdfs_20261226.csv")}
    return [{**rows[q], "label": lab} for q, lab in PDF_LABELS.items() if q in rows]


def _num(v) -> str:
    """Seed values as plain text: 1300 -> '1,300', 7.47 -> '7.47'."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return f"{int(f):,}" if f.is_integer() else f"{f:g}"


def glance(labs: list[dict], root: Path) -> list[dict]:
    """'At a glance' cards: EPA's results in plain words, from curated and seed data only."""
    seed = {r["quantity"]: r for r in _rows(root / "data/seed/epa_results_pdfs_20261226.csv")}
    by = {x["label"]: x for x in labs}

    def v(q):
        return _num(seed[q]["value"]) if q in seed else None

    cards = []
    air = by.get(MEDIUM_LABELS["air_filter"])
    if air:
        nd = sum(n for k, n in air["counts"] if k.upper() in ("NON DETECT", "ND"))
        cards.append({"title": "Air filters during the event",
                      "big": ("all non-detect" if nd == air["n"]
                              else f"{nd} of {air['n']} non-detect"),
                      "small": f"{air['n']} locations"})
    soil = by.get(MEDIUM_LABELS["soil_nonstructure"])
    if soil:
        c = dict(soil["counts"])
        small = f"{c['pending']} still pending" if c.get("pending") else ""
        if v("soil_rml_stated"):
            small += f"{'; ' if small else ''}EPA's comparison level: {v('soil_rml_stated')} mg/kg"
        cards.append({"title": "Soil away from buildings",
                      "big": f"{c.get('below background', 0)} of {soil['n']} below background",
                      "small": small})
    if v("water_25nov_all_nd") and v("pws_post_detected") and v("sw_post_detected"):
        later = int(float(seed["pws_post_detected"]["value"])
                    + float(seed["sw_post_detected"]["value"]))
        cards.append({"title": "Water",
                      "big": "lead measured in some samples",
                      "small": (f"All {v('water_25nov_all_nd')} samples from 25 Nov non-detect. "
                                f"Later: {later} measured, up to {v('pws_post_max')} µg/L. "
                                f"Before the detonation: {v('sw_pre_detected')} measured, up "
                                f"to {v('sw_pre_max')} µg/L.")})
    if v("res_soil_max_post_sw_10_15mi"):
        cards.append({"title": "Homes (EPA summary by area)",
                      "big": f"highest yard soil {v('res_soil_max_post_sw_10_15mi')} mg/kg",
                      "small": "after the detonation, southwest 10-15 miles (199 before); "
                               "a single highest value, not an average"})
    return cards


def gone_pages(raw: Path, logs: Path | None = None) -> list[dict]:
    """Sources retired because the publisher removed the page (ADR 0018), with the last
    archived copy. Reads the source registry and raw manifests only."""
    from konis.capture.sources import SOURCES
    out = []
    for src in SOURCES:
        if not src.retired:
            continue
        mans = sorted((raw / src.source_id).glob("*/*.manifest.json"))
        if not mans:
            continue
        man = json.loads(mans[-1].read_text())
        seen = (last_ok_check(logs, src.source_id) if logs else None) or man["fetched_at_utc"]
        out.append({"source_id": src.source_id, "url": src.url, "publisher": src.publisher,
                    "reason": src.retired,
                    "fetched_at_utc": man["fetched_at_utc"], "last_seen_utc": seen,
                    "archived": f"{BLOB}/{mans[-1].parent.relative_to(raw.parent.parent)}/"
                                f"{man['file']}"})
    return out


# ----------------------------------------------------------------------------- chart

def panel(station: str, km: float, pts: list[dict], t0: datetime, t1: datetime,
          vmax: float) -> str:
    """One small multiple: stems from the zero baseline, a dot per reading."""
    w, h, pl, pr, pt, pb = 320, 150, 44, 10, 26, 26
    span = (t1 - t0).total_seconds() or 1

    def x(t):
        return pl + (t - t0).total_seconds() / span * (w - pl - pr)

    def y(v):
        return h - pb - v / vmax * (h - pt - pb)

    nz = sum(1 for p in pts if not p["zero"])
    el = [(f'<figure class="panel"><svg viewBox="0 0 {w} {h}" role="img" '
          f'aria-label="{_e(station)}: {len(pts)} readings, {nz} reported above zero">'),
          f'<text x="{pl}" y="16" class="ptitle">{_e(station)} · {km:.0f} km</text>',
          f'<line x1="{pl}" y1="{y(0)}" x2="{w - pr}" y2="{y(0)}" class="axis"/>']
    for frac in (0.5, 1.0):
        v = vmax * frac
        el.append(f'<line x1="{pl}" y1="{y(v):.1f}" x2="{w - pr}" y2="{y(v):.1f}" class="grid"/>'
                  f'<text x="{pl - 4}" y="{y(v) + 3:.1f}" class="tick" text-anchor="end">'
                  f'{v:.3f}</text>')
    el.append(f'<text x="{pl - 4}" y="{y(0) + 3:.1f}" class="tick" text-anchor="end">0</text>')
    for p in pts:
        cx, cy = x(p["t"]), y(p["v"])
        tip = (f'{p["t"].strftime("%d %b %H:%M")} UTC: '
               + ("reported 0" if p["zero"] else f'{p["v"]:.4f} µg/m³'))
        if p["zero"]:
            el.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6" class="zero">'
                      f'<title>{_e(tip)}</title></circle>')
        else:
            el.append(f'<line x1="{cx:.1f}" y1="{y(0):.1f}" x2="{cx:.1f}" y2="{cy:.1f}" '
                      f'class="stem"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" class="dot">'
                      f'<title>{_e(tip)}</title></circle>')
    el.append(f'<text x="{pl}" y="{h - 6}" class="tick">{t0:%d %b}</text>'
              f'<text x="{w - pr}" y="{h - 6}" class="tick" text-anchor="end">{t1:%d %b}</text>')
    el.append("</svg>")
    el.append(f'<figcaption>{len(pts)} readings · {nz} above zero · max '
              f'{max(p["v"] for p in pts):.4f} µg/m³</figcaption></figure>')
    return "".join(el)


# ----------------------------------------------------------------------------- page

CSS = """
:root{--bg:#ffffff;--text:#191919;--muted:#666666;--rule:#e2e2e2;--series:#257de0;
--zero:#b0b0b0;--card:#f7f7f7;--warn:#9a5b00}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#191919;--text:#efefef;
--muted:#9c9c9c;--rule:#383838;--series:#338ced;--zero:#5c5c5c;--card:#222222;--warn:#fbb315}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);
font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.7rem;margin:0 0 4px}h2{font-size:1.2rem;margin:36px 0 8px;
border-top:1px solid var(--rule);padding-top:20px}
.muted{color:var(--muted)}.note{background:var(--card);border-left:3px solid var(--muted);
padding:10px 14px;margin:14px 0;border-radius:4px}
a{color:var(--series)}.grid4{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));
gap:12px}.panel{margin:0;background:var(--card);border-radius:6px;padding:6px}
.panel svg{width:100%;height:auto;display:block}.panel figcaption{font-size:.82rem;
color:var(--muted);padding:0 6px 4px}
.ptitle{font-size:12px;fill:var(--text);font-weight:600}.tick{font-size:10px;fill:var(--muted)}
.axis{stroke:var(--muted);stroke-width:1}.grid{stroke:var(--rule);stroke-width:1}
.dot{fill:var(--series);stroke:var(--card);stroke-width:2}.stem{stroke:var(--series);stroke-width:2}
.zero{fill:var(--zero)}
table{border-collapse:collapse;width:100%;font-size:.9rem}td,th{text-align:left;
padding:5px 8px;border-bottom:1px solid var(--rule);vertical-align:top;overflow-wrap:anywhere}
details summary{cursor:pointer;color:var(--series);margin:8px 0}
.tablewrap{overflow-x:auto}.fail{color:var(--warn);font-weight:600}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.fact{background:var(--card);border-radius:6px;padding:12px}.fact b{display:block;font-size:1.25rem}
"""


def build(out: Path, root: Path = Path(".")) -> Path:
    curated, raw = root / "data/curated", root / "data/raw"
    xs = xact(curated)
    allp = [p for v in xs.values() for p in v]
    vmax = max([0.005] + [p["v"] for p in allp]) * 1.1
    t0 = min((p["t"] for p in allp), default=datetime.now(UTC))
    t1 = max((p["t"] for p in allp), default=datetime.now(UTC))
    day, hrows = health(curated)
    notice = xact_notice(t1 if allp else None,
                         last_ok_check(root / "data/capture_log", "epa_xact_metals"))
    latest = latest_capture(raw)
    docs = documents(raw)
    gone = gone_pages(raw, root / "data/capture_log")
    labs = lab_results(curated)
    pdfs = pdf_results(root)
    hrows = [r for r in hrows if r["source_id"] not in {g["source_id"] for g in gone}]
    seed = _rows(root / "data/seed/army_model_20261124.csv")
    area = {r["quantity"]: r["value"] for r in seed}
    built = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")

    panels = "".join(panel(s, v[0]["km"], v, t0, t1, vmax) for s, v in xs.items())
    failing = [r for r in hrows if int(r["runs_failed"]) > 0]
    hlist = "".join(
        f'<tr><td>{_e(r["source_id"])}</td><td>{r["runs_ok"]}/{r["runs"]}</td>'
        f'<td class="{"fail" if int(r["runs_failed"]) else ""}">'
        f'{_e(r["last_failure_detail"] or "")}</td></tr>' for r in hrows)
    flist = ("" if not failing else
             '<div class="tablewrap"><table><tr><th>Source</th><th>Runs ok</th>'
             '<th>Last failure</th></tr>' + "".join(
                 f'<tr><td>{_e(r["source_id"])}</td><td>{r["runs_ok"]}/{r["runs"]}</td>'
                 f'<td class="fail">{_e(r["last_failure_detail"])}</td></tr>' for r in failing)
             + "</table></div>")
    dlist = "".join(
        f'<tr><td><a href="{_e(d["url"])}">{_e(d["name"])}</a></td>'
        f'<td>{_e(d["publisher"])}</td><td>{_e(d["fetched_at_utc"][:16].replace("T", " "))}</td>'
        f'<td><a href="{_e(d["archived"])}">archived copy</a></td></tr>' for d in docs)

    labs_html = "" if not labs else (
        "<h2>Details: EPA's results maps</h2><p>As EPA published them on its sampling maps, "
        "counted by EPA's own labels. The maps do not give the detection limits behind "
        "&ldquo;NON DETECT&rdquo; or the background levels behind &ldquo;below "
        "background&rdquo;. Soil lab results carry EPA's laboratory qualifier codes (such "
        "as D, U, UJ), which the map does not define; a value with a &ldquo;U&rdquo; code is "
        "commonly a reporting limit rather than a measured amount, so konis does not "
        "summarise these numbers. konis has archived these maps since 1 December 2026 "
        "(soil results since 7 December); earlier versions were not captured.</p>"
        '<div class="tablewrap"><table><tr><th>What was sampled</th>'
        "<th>As published</th><th>Last change archived (UTC)</th></tr>" + "".join(
            f'<tr><td>{_e(x["label"])} ({x["n"]})</td><td>'
            + "<br>".join(f"{n} {_e(k)}" for k, n in x["counts"])
            + f'</td><td>{_e(x["updated"][:16].replace("T", " "))}</td></tr>' for x in labs)
        + f'</table></div><p class="muted">Data table: <a href="{BLOB}/data/curated/'
        'epa_sampling_results.csv">epa_sampling_results.csv</a>.</p>')
    pdfs_html = "" if not pdfs else (
        "<h2>Details: EPA's results documents (posted by 26 December)</h2><p>Copied by hand from "
        "six summary PDFs on EPA's response site, each figure with its archived file and page. "
        "Values are as EPA published them; konis does not say what caused any value or "
        "whether it is a health concern. EPA's residential summary uses reporting limits in "
        "place of non-detects in its averages and minimums.</p>"
        '<div class="tablewrap"><table><tr><th>Figure</th><th>Value</th></tr>'
        + "".join(
            f'<tr><td>{_e(x["label"])} <span class="muted">(<a href="{BLOB}/data/raw/'
            f'{_e(x["raw_file"])}">PDF</a>, p. {_e(x["page"])})</span></td>'
            f'<td style="white-space:nowrap">{_e(x["value"])}'
            + ("" if x["units"] in ("records", "locations") else f' {_e(x["units"])}')
            + "</td></tr>" for x in pdfs)
        + f'</table></div><p class="muted">All figures: <a href="{BLOB}/data/seed/'
        'epa_results_pdfs_20261226.csv">epa_results_pdfs_20261226.csv</a>.</p>')
    gone_html = "" if not gone else (
        "<h2>Official pages that have disappeared</h2><p>Official pages that stopped loading after konis "
        "archived them. &ldquo;Last loaded&rdquo; is the last time the page opened; it had not "
        "changed since the archived copy was saved.</p>"
        '<div class="tablewrap"><table><tr><th>Page</th><th>Publisher</th>'
        "<th>Last loaded (UTC)</th><th>Archived copy</th></tr>" + "".join(
            f'<tr><td>{_e(g["url"])}</td><td>{_e(g["publisher"])}</td>'
            f'<td>{_e(g["last_seen_utc"][:16].replace("T", " "))}</td>'
            f'<td><a href="{_e(g["archived"])}">saved '
            f'{_e(g["fetched_at_utc"][:16].replace("T", " "))}</a></td></tr>' for g in gone)
        + "</table></div>")

    cards = glance(labs, root)
    cards_html = "".join(
        f'<div class="fact"><span class="muted">{_e(c["title"])}</span><b>{_e(c["big"])}</b>'
        f'<span class="muted">{_e(c["small"])}</span></div>' for c in cards)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IAAAP detonation: what has been published</title><style>{CSS}</style></head><body><main>
<h1>Iowa Army Ammunition Plant detonation: what has been published</h1>
<p class="muted">On 25 November 2026 the Army destroyed degraded lead azide at the Iowa Army
Ammunition Plant near Middletown, Iowa. This page shows what the EPA and other agencies have
published about it since. It comes from konis, an independent archive that saves a copy of each
official update. Page updated {built}.</p>
<div class="note"><b>Unofficial and independent.</b> Not public health or medical advice; not
affiliated with the EPA, the U.S. Army or any state agency. For health questions and official
guidance:
<a href="https://hhs.iowa.gov/health-prevention/environmental-health/lead-exposure-surveillance">Iowa HHS</a> ·
<a href="https://response.epa.gov/site/site_profile.aspx?site_id=17211">EPA</a> ·
<a href="https://www.army.mil/asc">U.S. Army</a> ·
<a href="https://homelandsecurity.iowa.gov/iowa-army-munitions-disposition-resources">Iowa HSEMD</a> ·
<a href="https://epa.illinois.gov/iowa-plant-updates.html">Illinois EPA</a> ·
<a href="https://dnr.mo.gov/iowa-lead-azide-detonation">Missouri DNR</a></div>

<h2>At a glance: EPA's results so far</h2>
<div class="facts">{cards_html}</div>
<p>These are EPA's own results and words. konis does not say what caused any value or whether
any value is a health concern; that is for EPA and the state health departments. Lead is found
in soil and water even without an event like this, which is why EPA compares results with
samples taken before the detonation and with background levels.</p>

{labs_html}
{pdfs_html}

<h2>What the terms mean</h2>
<ul>
<li><b>Non-detect (ND):</b> the lab did not find lead above the smallest amount its test can
measure (the <i>reporting limit</i>). It does not prove there was no lead at all.</li>
<li><b>Below background:</b> EPA's label for a soil result no higher than the lead normally
found in local soil. EPA has not published the background levels it used.</li>
<li><b>RML (Removal Management Level):</b> a level EPA uses to help decide whether a cleanup
may be needed. EPA states 200 mg/kg for lead in soil here.</li>
<li><b>Units:</b> mg/kg is milligrams of lead per kilogram of soil; µg/L is micrograms per
litre of water; µg/ft² is micrograms per square foot of a wiped surface; µg/m³ is micrograms
per cubic metre of air.</li>
</ul>

<h2>Real-time air monitors</h2>
{notice}
<details><summary>Show the readings from EPA's four real-time lead monitors</summary>
<p>Each panel is one monitor, nearest the plant first; all four lie south-west of it.
Grey points are readings EPA reported as 0; blue stems are readings reported above 0
(hover for the value). For scale, the short-term screening level cited on EPA's map is
32 µg/m³, thousands of times higher than the top of these axes.</p>
<div class="grid4">{panels}</div>
<p class="muted">EPA has not published these monitors' detection limit, so a reported 0 is not
"no lead" and a small positive value is not a confirmed detection. EPA's own map rounds to one
decimal place and shows these values as 0.0. Data table:
<a href="{BLOB}/data/curated/xact_lead.csv">xact_lead.csv</a>.</p></details>

{gone_html}

<h2>Background</h2>
<ul>
<li><b>Detonation time:</b> about 9:00 a.m. CST on 25 November 2026, as the Army states; a
public seismometer 37 km away agrees.</li>
<li><b>The Army's forecast:</b> before the event, the Army modelled lead settling above EPA's
floor-dust level (5 µg/ft²) over about {_e(area.get("surface_deposition_area_ge_5_ug_ft2", "?"))}
square miles and above the window-sill level (100 µg/ft²) over about
{_e(area.get("surface_deposition_area_ge_100_ug_ft2", "?"))} square miles, in a band to the
south-west. This was a model, not a measurement.</li>
<li><b>How long konis keeps collecting:</b> every 30 minutes for now; then once a day, at the
latest from 23 February 2027, until collection ends on 30 April 2027
(<a href="{BLOB}/docs/adr/0003-capture-schedule.md">rules set in advance</a>).</li>
</ul>

<h2>For data users</h2>
<p>Latest capture: <b>{_e((latest or "none")[:16].replace("T", " "))} UTC</b> (every 30
minutes). <a href="{REPO}">Repository and README</a> ·
<a href="{REPO}/releases">weekly data releases</a> ·
<a href="{BLOB}/docs/lessons.md">lessons</a> ·
<a href="{BLOB}/LICENSE-DATA.md">data license</a>.</p>
<details><summary>Archived official documents ({len(docs)})</summary>
<p>Newest first. Each links to the publisher's copy and to konis's archived copy, which stays
available if the publisher's link changes.</p>
<div class="tablewrap"><table><tr><th>Document</th><th>Publisher</th>
<th>Latest version archived (UTC)</th><th></th></tr>{dlist}</table></div></details>
<details><summary>Capture health{f", {day}" if day else ""}: {
"all sources OK" if not failing else f"{len(failing)} source(s) with a failed run"}</summary>
{flist}<div class="tablewrap"><table>
<tr><th>Source</th><th>Runs ok</th><th>Last failure</th></tr>{hlist}</table></div></details>
</main></body></html>
"""
    out.mkdir(parents=True, exist_ok=True)
    p = out / "index.html"
    p.write_text(page)
    return p
