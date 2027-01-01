#!/usr/bin/env python3
"""Generate BusJatri's crawlable updates hub (/updates.html) and curated top-300
verified express/private bus profiles (/bus/<slug>.html) with registration numbers.

Wait-safe for Cloudflare Pages' 20,000-file cap: caps static /bus/ profiles to
300 rich, high-value buses (>=8 timed stops + valid WB registration number, plus
recent featured additions), keeping repo file count cleanly ~14,300.
"""

from datetime import date
import html
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from components.footer import footer_html
from components.header import header_html
from components.icons import svg_icon
from content.route_content import bn_num, bn_place
from geo.route_geo import calculate_approx_time, calculate_fare, calculate_route_distance, format_duration

BASE = "https://busjatri.in"
DATA_PATH = ROOT / "data" / "busjatri_data.json"
BUS_DIR = ROOT / "bus"
MAX_BUS_PAGES = 300

GA4_HEAD = (
    '<!-- Google tag (gtag.js) - GA4 -->\n'
    '<script async src="https://www.googletagmanager.com/gtag/js?id=G-L4E3D1YX9X"></script>\n'
    "<script>\n"
    "  window.dataLayer = window.dataLayer || [];\n"
    "  function gtag(){dataLayer.push(arguments);}\n"
    "  try{\n"
    "    var _c=localStorage.getItem('bj-consent');\n"
    "    gtag('consent','default',{analytics_storage:_c==='accepted'?'granted':'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});\n"
    "    if(_c==='rejected')window['ga-disable-G-L4E3D1YX9X']=true;\n"
    "  }catch(e){}\n"
    "  gtag('js', new Date());\n"
    "  gtag('config', 'G-L4E3D1YX9X');\n"
    "</script>"
)

FEATURED_IDS = [
    "shyamashree-manbazar-purulia",
    "monalisha-wb55a5078-tatanagar",
    "safar-khatra-kolkata-667",
    "tufan-gold-haludkanali-kolkata-esplanade-4378",
    "rocket-jhilimili-kolkata-4276",
    "sbstc-bankura-karunamoyee",
    "sbstc-bandwan-kolkata-4922",
    "ishika-traders-asansol-digha-4022",
    "jinia-ac-coach-night-asansol-digha-border-0",
    "nbstc-malda-dinhata-4431",
    "nbstc-coochbehar-kolkata-4734",
    "kalyan-dinhata-siliguri-1334",
]

TOP_CORRIDORS = [
    ("Durgapur", "Kolkata"),
    ("Alipurduar", "Siliguri"),
    ("Asansol", "Kolkata"),
    ("Khatra", "Kolkata"),
    ("Midnapur", "Kolkata"),
    ("Bishnupur", "Kolkata"),
    ("Manbazar", "Tatanagar"),
    ("Manbazar", "Purulia"),
    ("Purulia", "Bandwan"),
    ("Bankura", "Kolkata"),
    ("Kolkata", "Malda"),
    ("Esplanade", "Amta"),
]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def clean_place(s):
    return re.sub(r"\s+", " ", str(s or "").strip())


def clean_reg(reg):
    r = re.sub(r"\s+", " ", str(reg or "").strip()).upper()
    if not r or r in ("NOT AVAILABLE", "N/A", "NONE", "-"):
        return ""
    return r.split("&")[0].strip()


def pick_buses(buses):
    by_id = {b.get("id"): b for b in buses if b.get("id")}
    selected = []
    seen_slugs = set()

    def _try_add(b):
        if not b:
            return False
        bid = slug(b.get("id") or "")
        if not bid or bid in seen_slugs:
            return False
        if not (clean_place(b.get("origin")) and clean_place(b.get("destination"))):
            return False
        seen_slugs.add(bid)
        selected.append((bid, b))
        return True

    for fid in FEATURED_IDS:
        _try_add(by_id.get(fid))

    cands = []
    for b in buses:
        reg = clean_reg(b.get("reg_no"))
        if not re.match(r"^WB[- ]?\d", reg):
            continue
        stops = b.get("stoppages") or []
        timed = sum(
            1 for s in stops if (s.get("up_time") or "").strip() or (s.get("down_time") or "").strip()
        )
        if timed >= 8 and len(stops) >= 10:
            has_ret = any((s.get("down_time") or "").strip() for s in stops)
            cands.append((timed + (3 if has_ret else 0), len(stops), slug(b.get("id") or ""), b))

    cands.sort(key=lambda x: (-x[0], -x[1], x[2]))
    for _, _, _, b in cands:
        if len(selected) >= MAX_BUS_PAGES:
            break
        _try_add(b)
    return selected


def _make_unique_title(b, bid, used_titles):
    name = clean_place(b.get("bus_name")) or "Bus Service"
    reg = clean_reg(b.get("reg_no"))
    o = re.sub(r"\s*\([^)]*\)", "", clean_place(b.get("origin"))).strip()
    d = re.sub(r"\s*\([^)]*\)", "", clean_place(b.get("destination"))).strip()
    dep = (b.get("departure_time") or "").strip()

    short_name = name if len(name) <= 22 else name[:21].rstrip()
    candidates = []
    if reg:
        candidates.append(f"{short_name} ({reg}) {o}–{d} | BusJatri")
        candidates.append(f"{short_name} {reg} Bus Time | BusJatri")
    if dep:
        candidates.append(f"{short_name} {o}–{d} ({dep}) | BusJatri")
    candidates.append(f"{short_name} {o}–{d} Timetable | BusJatri")
    candidates.append(f"{short_name} {o}–{d} | BusJatri")
    candidates.append(f"{short_name} Bus Schedule ({bid[:8]}) | BusJatri")

    picked = next((c for c in candidates if len(c) <= 62 and c.lower() not in used_titles), None)
    if not picked:
        base = f"{short_name[:18]} ({bid[:10]})"
        picked = f"{base} | BusJatri"
        n = 2
        while picked.lower() in used_titles:
            picked = f"{short_name[:14]} #{n} ({bid[:8]}) | BusJatri"
            n += 1
    used_titles.add(picked.lower())
    return picked


def _trim_desc(txt, limit=155):
    txt = " ".join(str(txt or "").split())
    if len(txt) <= limit:
        return txt
    cut = txt[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-&")
    return (cut + ".") if cut and not cut.endswith((".", "!", "?")) else (cut or txt[:limit])


def render_bus_page(bid, b, title, route_stems, last_updated):
    name = clean_place(b.get("bus_name")) or "Bus Service"
    operator = clean_place(b.get("operator"))
    if operator in ("", "—", "-"):
        operator = "Private Operator" if "govt" not in (b.get("bus_type") or "").lower() else "WB Govt Transport"
    reg = clean_reg(b.get("reg_no")) or clean_place(b.get("reg_no"))
    o = clean_place(b.get("origin"))
    d = clean_place(b.get("destination"))
    dep = (b.get("departure_time") or "").strip() or "Check Stand"
    arr = (b.get("arrival_time") or "").strip()
    stops = b.get("stoppages") or []
    bt = clean_place(b.get("bus_type")) or "Bus Service"
    is_govt = any(k in f"{bt} {operator} {name}".lower() for k in ("gov", "sbstc", "nbstc", "wbtc", "cstc"))
    is_ac = "ac" in f"{bt} {name}".lower() or "volvo" in f"{bt} {name}".lower()

    dist_km = calculate_route_distance(stops, origin=o, destination=d)
    dur_mins = calculate_approx_time(dist_km, "AC Express" if is_ac else "Ordinary") if dist_km else None
    dur_text = format_duration(dur_mins) if dur_mins else {"en": "—", "bn": "—"}
    fare_ord = calculate_fare(dist_km, "Ordinary") if dist_km else None
    fare_ac = calculate_fare(dist_km, "AC") if (dist_km and is_ac) else None
    fare_lbl = (fare_ac or fare_ord)["label_en"] if (fare_ac or fare_ord) else "Verify on board"

    desc = _trim_desc(
        f"{name}" + (f" ({reg})" if reg else "") +
        f" {o} to {d} bus time table: departs {dep}, {len(stops)} stoppages" +
        (f", ~{round(dist_km)} km" if dist_km else "") +
        f", return timings & WB stage fare on BusJatri."
    )
    canonical = f"{BASE}/bus/{bid}"
    route_stem = f"{slug(o)}-to-{slug(d)}"
    has_route_page = route_stem in route_stems

    rows_html = []
    for idx, st in enumerate(stops, 1):
        sname = clean_place(st.get("name"))
        up_t = (st.get("up_time") or "").strip() or "—"
        dn_t = (st.get("down_time") or "").strip() or "—"
        s_cls = " class='is-end'" if (idx == 1 or idx == len(stops)) else ""
        rows_html.append(
            f"<tr{s_cls}><td>{idx}</td><td><strong>{esc(sname)}</strong></td><td>{esc(up_t)}</td><td>{esc(dn_t)}</td></tr>"
        )

    reg_chip = f'<span class="bj-reg-chip">{esc(reg)}</span>' if reg else ""
    tier_chip = '<span class="badge-govt">Govt</span>' if is_govt else '<span class="badge-pvt">Private</span>'
    route_link = (
        f'<a class="op-cta" href="../bus-time-table/{esc(route_stem)}"><span class="label-en">All {esc(o)} → {esc(d)} Buses &rsaquo;</span>'
        f'<span class="label-bn">সব {esc(bn_place(o))} → {esc(bn_place(d))} বাস &rsaquo;</span></a>'
        if has_route_page else ""
    )

    schema_trip = {
        "@context": "https://schema.org",
        "@type": "BusTrip",
        "name": f"{name} ({o} to {d})",
        "busName": name,
        "provider": {"@type": "Organization", "name": operator},
        "departureBusStop": {"@type": "BusStation", "name": f"{o} Bus Stand"},
        "arrivalBusStop": {"@type": "BusStation", "name": f"{d} Bus Stand"},
    }
    schema_bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
            {"@type": "ListItem", "position": 2, "name": "Verified Fleet", "item": f"{BASE}/updates"},
            {"@type": "ListItem", "position": 3, "name": f"{name} ({o} to {d})", "item": canonical},
        ],
    }

    body = f"""
<style>
.bj-bus-hero{{padding:18px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.13));border-radius:16px;margin-bottom:18px}}
.bj-bus-badges{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px;font-size:12px;font-weight:700}}
.bj-reg-chip{{font-family:var(--font-mono,monospace);background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610);padding:3px 9px;border-radius:999px;border:1px solid var(--line)}}
.badge-govt{{background:var(--govt-soft,rgba(53,96,138,.12));color:var(--govt,#35608a);padding:3px 9px;border-radius:999px}}
.badge-pvt{{background:var(--maroon-soft,rgba(161,59,46,.13));color:var(--maroon,#a13b2e);padding:3px 9px;border-radius:999px}}
.bj-bus-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:14px 0}}
.bj-stat-box{{background:var(--bg,#f5efe1);border:1px solid var(--line);border-radius:12px;padding:10px 12px}}
.bj-stat-box small{{display:block;font-size:11px;color:var(--ink-dim,#5e5645);text-transform:uppercase;letter-spacing:.04em;margin-bottom:3px}}
.bj-stat-box strong{{font-size:15px;color:var(--ink,#211c16)}}
.bj-stop-tbl{{width:100%;border-collapse:collapse;background:var(--surface,#fffcf4);border:1px solid var(--line);border-radius:14px;overflow:hidden;font-size:14px}}
.bj-stop-tbl th,.bj-stop-tbl td{{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line)}}
.bj-stop-tbl th{{background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610);font-size:12px;text-transform:uppercase;letter-spacing:.04em}}
.bj-stop-tbl tr.is-end td{{background:color-mix(in srgb,var(--amber-soft,#f6e7c6) 45%,transparent)}}
.bj-cta-row{{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 4px}}
</style>
<nav class="breadcrumb" aria-label="Breadcrumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="../updates"><span class="label-en">Verified Updates</span><span class="label-bn">যাচাইকৃত তালিকা</span></a> › <span>{esc(name)}</span></nav>
<section class="bj-bus-hero">
  <div class="bj-bus-badges">{tier_chip}{reg_chip}<span>{esc(bt)}</span></div>
  <h1 style="margin:0 0 6px;font-family:var(--font-display,Georgia,serif);font-size:clamp(1.35rem,4vw,1.8rem);line-height:1.25">{esc(name)}: {esc(o)} → {esc(d)}</h1>
  <p style="margin:0;color:var(--ink-dim,#5e5645);font-size:14px"><span class="label-en">Verified timetable &amp; en-route stoppages for {esc(o)} to {esc(d)} ({len(stops)} stops)</span><span class="label-bn">{esc(bn_place(o))} থেকে {esc(bn_place(d))} রুটের যাচাইকৃত সময়সূচি ও স্টপেজ তালিকা</span></p>
  <div class="bj-bus-grid">
    <div class="bj-stat-box"><small><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></small><strong>{esc(dep)}</strong></div>
    <div class="bj-stat-box"><small><span class="label-en">Arrival / Duration</span><span class="label-bn">পৌঁছানোর সময়</span></small><strong>{esc(arr or dur_text["en"])}</strong></div>
    <div class="bj-stat-box"><small><span class="label-en">Approx Distance</span><span class="label-bn">আনুমানিক দূরত্ব</span></small><strong>{f"~{round(dist_km)} km" if dist_km else "Regional"}</strong></div>
    <div class="bj-stat-box"><small><span class="label-en">Est. WB Fare</span><span class="label-bn">আনুমানিক ভাড়া</span></small><strong>{esc(fare_lbl)}</strong></div>
  </div>
  <div class="bj-cta-row">
    <a class="op-cta" href="../#/bus/{esc(b.get('id'))}?full=1"><span class="label-en">Open Live Interactive View &rsaquo;</span><span class="label-bn">লাইভ ইন্টারঅ্যাক্টিভ ভিউ &rsaquo;</span></a>
    {route_link}
  </div>
</section>
<section class="seo-section">
  <h2 style="font-family:var(--font-display,Georgia,serif);font-size:1.2rem;margin:0 0 10px"><span class="label-en">Full Stoppage Timetable ({len(stops)} Stops)</span><span class="label-bn">সম্পূর্ণ স্টপেজ সময়সূচি ({bn_num(len(stops))}টি স্টপ)</span></h2>
  <div style="overflow-x:auto">
    <table class="bj-stop-tbl">
      <thead><tr><th>#</th><th><span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span></th><th><span class="label-en">Up Time</span><span class="label-bn">যাওয়ার সময়</span></th><th><span class="label-en">Return (Down)</span><span class="label-bn">ফেরার সময়</span></th></tr></thead>
      <tbody>{"".join(rows_html)}</tbody>
    </table>
  </div>
  <p class="trust-note" style="margin-top:14px">Last verified dataset update: {esc(last_updated)} · Operator: {esc(operator)} · Confirm local stand timings before overnight or holiday travel.</p>
</section>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta name="theme-color" content="#b8791f">
<link rel="stylesheet" href="../css/seo.bundle.css">
{GA4_HEAD}
<script type="application/ld+json">{json.dumps(schema_bc, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(schema_trip, ensure_ascii=False)}</script>
</head>
<body>
{header_html()}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:860px">
{body}
</main>
{footer_html("../")}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>"""


def render_updates_page(selected, route_stems, meta):
    last_updated = meta.get("last_updated") or date.today().isoformat()
    total_buses = meta.get("total_buses", 6586)
    total_routes = meta.get("total_routes", 3897)
    corridor_cards = []
    for o, d in TOP_CORRIDORS:
        st = f"{slug(o)}-to-{slug(d)}"
        href = f"bus-time-table/{st}" if st in route_stems else "bus-time-table/"
        corridor_cards.append(
            f'<a class="rel-chip" href="{esc(href)}"><span class="label-en">{esc(o)} → {esc(d)}</span>'
            f'<span class="label-bn">{esc(bn_place(o))} → {esc(bn_place(d))}</span></a>'
        )

    fleet_items = []
    for bid, b in selected:
        name = clean_place(b.get("bus_name")) or "Bus"
        reg = clean_reg(b.get("reg_no"))
        o = clean_place(b.get("origin"))
        d = clean_place(b.get("destination"))
        dep = (b.get("departure_time") or "").strip() or "Daily"
        badge = f" · {esc(reg)}" if reg else ""
        fleet_items.append(
            f'<a class="bj-fleet-item" href="bus/{esc(bid)}">'
            f'<div class="bj-fi-top"><strong>{esc(name)}</strong><span>{esc(dep)}{badge}</span></div>'
            f'<div class="bj-fi-sub">{esc(o)} → {esc(d)} ({len(b.get("stoppages") or [])} stops)</div>'
            f'</a>'
        )

    title = "Recently Verified West Bengal Bus Timetables | BusJatri"
    desc = (
        f"Latest {last_updated} verified West Bengal bus updates: {total_buses:,}+ buses, "
        "newly audited SBSTC/NBSTC/private routes & top registered fleet schedules."
    )
    canonical = f"{BASE}/updates"
    schema_bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
            {"@type": "ListItem", "position": 2, "name": "Recently Verified Timetables", "item": canonical},
        ],
    }

    body = f"""
<style>
.bj-upd-hero{{padding:18px;background:var(--surface,#fffcf4);border:1px solid var(--line);border-radius:16px;margin-bottom:18px}}
.bj-upd-list{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin-top:12px}}
.bj-fleet-item{{display:block;padding:12px 14px;background:var(--surface,#fffcf4);border:1px solid var(--line);border-radius:12px;text-decoration:none;color:var(--ink,#211c16);transition:border-color .15s}}
.bj-fleet-item:hover{{border-color:var(--amber,#b8791f)}}
.bj-fi-top{{display:flex;justify-content:space-between;gap:8px;align-items:baseline;font-size:14px}}
.bj-fi-top strong{{color:var(--op-ink,#7c2319)}}
.bj-fi-top span{{font-size:11.5px;font-family:var(--font-mono,monospace);color:var(--amber-ink,#6b4610);white-space:nowrap}}
.bj-fi-sub{{font-size:12.5px;color:var(--ink-dim,#5e5645);margin-top:4px}}
.bj-upd-filter{{width:100%;max-width:420px;padding:10px 14px;border-radius:999px;border:1px solid var(--line-strong,rgba(33,28,22,.2));background:var(--surface,#fffcf4);color:var(--ink);font:500 14px var(--font-body);margin:8px 0 4px}}
</style>
<nav class="breadcrumb" aria-label="Breadcrumb"><a href="./"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <span><span class="label-en">Verified Updates</span><span class="label-bn">যাচাইকৃত আপডেট</span></span></nav>
<section class="bj-upd-hero">
  <h1 style="margin:0 0 6px;font-family:var(--font-display,Georgia,serif);font-size:clamp(1.35rem,4vw,1.8rem)"><span class="label-en">Recently Verified West Bengal Bus Timetables</span><span class="label-bn">সাম্প্রতিক যাচাইকৃত পশ্চিমবঙ্গ বাস সময়সূচি</span></h1>
  <p style="margin:0;color:var(--ink-dim,#5e5645);font-size:14.5px;line-height:1.55"><span class="label-en">Updated <strong>{esc(last_updated)}</strong> across <strong>{total_buses:,}+ buses</strong> and <strong>{total_routes:,}+ routes</strong> — including Manbazar–Purulia, Bankura–Kolkata, NBSTC Dooars &amp; geo-mapped Bengal highway corridors.</span><span class="label-bn">সর্বশেষ আপডেট <strong>{esc(last_updated)}</strong> — <strong>{bn_num(total_buses)}+</strong> বাস ও <strong>{bn_num(total_routes)}+</strong> রুটের যাচাইকৃত সময়সূচি ও ভাড়ার তথ্য।</span></p>
  <ul style="margin:12px 0 0 18px;font-size:14px;line-height:1.65;color:var(--ink)">
    <li><strong>SHYAMASHREE (Manbazar → Purulia):</strong> Added verified 4:50 AM outbound &amp; 8:25 AM return via Kenda &amp; Chakaltore.</li>
    <li><strong>WB Stage-Carriage 3-Tier Fares:</strong> Ordinary, Express &amp; AC Volvo/Rocket fare estimates live across corridor pages.</li>
    <li><strong>Duplicate &amp; Hub Cleanup:</strong> Folded 24 A.C-tagged corridor splits and duplicate cross-source rows into canonical schedules.</li>
    <li><strong>Geo-Mapped SVG Corridors:</strong> Route pages now plot verified intermediate village &amp; town coordinates along true highway bearings.</li>
  </ul>
</section>
<section class="seo-section">
  <h2 style="font-family:var(--font-display,Georgia,serif);font-size:1.15rem;margin:0 0 10px"><span class="label-en">High-Demand Verified Corridors</span><span class="label-bn">জনপ্রিয় যাচাইকৃত রুট</span></h2>
  <div style="display:flex;flex-wrap:wrap;gap:8px">{"".join(corridor_cards)}</div>
</section>
<section class="seo-section">
  <h2 style="font-family:var(--font-display,Georgia,serif);font-size:1.15rem;margin:0 0 6px"><span class="label-en">Verified Bus Directory ({len(selected)} Registered Coaches)</span><span class="label-bn">রেজিস্ট্রেশন নম্বরসহ যাচাইকৃত বাস তালিকা ({bn_num(len(selected))})</span></h2>
  <input id="bjFleetFilter" class="bj-upd-filter" type="search" placeholder="Filter by bus name, reg no (WB55, WB39...) or route..." aria-label="Filter verified buses">
  <div id="bjFleetList" class="bj-upd-list">{"".join(fleet_items)}</div>
</section>
<script>
(function(){{
  var inp=document.getElementById('bjFleetFilter'),list=document.getElementById('bjFleetList');
  if(!inp||!list)return;
  var items=Array.prototype.slice.call(list.children);
  inp.addEventListener('input',function(){{
    var q=(inp.value||'').toLowerCase().trim();
    for(var i=0;i<items.length;i++){{
      items[i].style.display=(!q||items[i].textContent.toLowerCase().indexOf(q)!==-1)?'':'none';
    }}
  }});
}})();
</script>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta name="theme-color" content="#b8791f">
<link rel="stylesheet" href="css/seo.bundle.css">
{GA4_HEAD}
<script type="application/ld+json">{json.dumps(schema_bc, ensure_ascii=False)}</script>
</head>
<body>
{header_html()}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:920px">
{body}
</main>
{footer_html("")}
<script defer src="js/seo.bundle.js"></script>
</body>
</html>"""


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data.get("buses") or []
    meta = data.get("meta") or {}
    last_updated = meta.get("last_updated") or date.today().isoformat()

    route_stems = {p.stem for p in (ROOT / "bus-time-table").glob("*.html") if p.name != "index.html"}
    selected = pick_buses(buses)

    BUS_DIR.mkdir(exist_ok=True)
    used_titles = set()
    live_files = set()
    for bid, b in selected:
        t = _make_unique_title(b, bid, used_titles)
        fn = f"{bid}.html"
        live_files.add(fn)
        (BUS_DIR / fn).write_text(
            render_bus_page(bid, b, t, route_stems, last_updated),
            encoding="utf-8",
        )

    removed = 0
    for stale in BUS_DIR.glob("*.html"):
        if stale.name not in live_files:
            stale.unlink()
            removed += 1

    (ROOT / "updates.html").write_text(
        render_updates_page(selected, route_stems, meta),
        encoding="utf-8",
    )
    print(f"gen_updates_and_fleet: updates.html + {len(selected)} bus/*.html (removed {removed} stale)")


if __name__ == "__main__":
    main()
