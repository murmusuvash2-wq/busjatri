#!/usr/bin/env python3
"""Generate reverse-direction route pages from return (down_time) data.

Many private buses run A->B in the morning and return B->A later, but only the
forward direction exists in busjatri_data.json as an origin/destination pair.
This script derives the return trip from the stoppages' down_time fields and
creates the missing <dest>-to-<origin>.html route pages, so both search
directions ("x to y bus" AND "y to x bus") have an exact-match page.

Only creates a page when:
  - the forward route has buses,
  - no buses exist for the reverse direction,
  - at least one bus has a usable down_time at the reverse origin stop.

Run AFTER gen_seo_pages.py (it rewrites the sitemap; we append). Idempotent.
"""
import html
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.content.route_content import bn_place, generate_about_route_html
BASE = "https://busjatri.in"
TODAY = date.today().isoformat()

GA4 = (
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
    "</script>\n"
)

HEAD_DARK = (
    '<script>(function(){try{var t=localStorage.getItem("bj-theme")||localStorage.getItem("seo-theme");'
    'if(t==="dark"||(!t&&window.matchMedia&&window.matchMedia("(prefers-color-scheme:dark)").matches))'
    'document.documentElement.setAttribute("data-theme","dark");}catch(e){}})();</script>\n'
)

TRUST = (
    '<div class="trust-note" role="note"><strong>Schedule data refreshed '
    + TODAY
    + '</strong> · Listed schedules can change; confirm with the operator before travel.</div>'
)

HEADER = """<header class="header">
  <div class="container header-inner">
    <a href="../" class="logo" style="text-decoration:none;color:inherit">
      <img class="brand-logo" src="/logo.png" alt="BusJatri" style="width:30px;height:30px;border-radius:50%">


      Bus<span>Jatri</span>
    </a>
    <nav style="display:flex;gap:10px;align-items:center;font-size:13px">
      <a href="../" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Home</a>
      <a href="./" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Routes</a>
      <a href="../via/" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Stops</a>
    </nav>
  </div>
</header>"""

from components.footer import footer_html
FOOTER = footer_html("../")

TIME_RE = re.compile(r"(\d{1,2}):(\d{2})\s*(AM|PM|am|pm|A\.M\.|P\.M\.)?")


def to_min(t):
    if not t:
        return None
    m = TIME_RE.search(str(t))
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), (m.group(3) or "").replace(".", "").upper()
    if ap == "AM":
        h = 0 if h == 12 else h
    elif ap == "PM":
        h = 12 if h == 12 else h + 12
    elif h > 23:
        return None
    return h * 60 + mi


def slug(v):
    return re.sub(r"[^a-z0-9]+", "-", str(v or "").lower()).strip("-")


def esc(v):
    return html.escape(str(v or ""), quote=True)


def badge_for(bus):
    bt = (bus.get("bus_type") or "").lower()
    if "gov" in bt or "sbstc" in bt or "nbstc" in bt or "wbtc" in bt:
        return '<span class="badge badge-govt">Govt</span>'
    if "ac" in bt and "non" not in bt:
        return '<span class="badge badge-ac">AC</span>'
    return '<span class="badge badge-priv">Private</span>'


def stop_time(b, name, key):
    for s in b.get("stoppages") or []:
        if norm_stop(s.get("name")) == norm_stop(name) and s.get(key):
            return s[key]
    return None

PLACE_ALIAS = {
    # merge spelling variants of the same place (must match gen_seo_pages.py)
    "Durgapur (Station)": "Durgapur Station",
}

def norm_stop(name):
    t = (name or "").strip()
    return PLACE_ALIAS.get(t, t)


def main():
    data = json.loads((ROOT / "data" / "busjatri_data.json").read_text(encoding="utf-8"))
    buses = data["buses"]

    fwd = defaultdict(list)
    for b in buses:
        o, dd = norm_stop(b.get("origin")), norm_stop(b.get("destination"))
        if o and dd and o != dd and o not in {"—"} and dd not in {"—"}:
            fwd[(o, dd)].append(b)

    via_dir = ROOT / "via"

    pages = 0
    added_urls = []
    written = set()
    for (o, dd), bs in fwd.items():
        if (dd, o) in fwd or not slug(o) or not slug(dd):
            continue
        # reverse trip dd->o; need down_time at dd (departure of return)
        rows = []
        for b in bs:
            dep = stop_time(b, dd, "down_time")
            arr = stop_time(b, o, "down_time")
            if dep:
                rows.append((to_min(dep) if to_min(dep) is None else to_min(dep), dep, arr, b))
            else:
                # untimed return service: still list it with an honest dash
                rows.append((None, "—", arr, b))
        _timed = [r for r in rows if r[0] is not None]
        if not _timed:
            # no timed return info at all -> no page (all-dash page is useless)
            continue
        if not rows:
            continue
        rows.sort(key=lambda r: (r[0] if r[0] is not None else 9999, str(r[3].get("bus_name") or "")))

        chips = []
        seen = set()
        for b in bs:
            for s in (b.get("stoppages") or []):
                n = (s.get("name") or "").strip()
                if n and n not in {o, dd, ""} and n not in seen and s.get("down_time"):
                    seen.add(n)
                    k = slug(n)
                    if (via_dir / (k + ".html")).exists():
                        chips.append(f'<a class="via-chip" href="../via/{k}">{esc(n)}</a>')
                    else:
                        chips.append(f'<span class="via-chip">{esc(n)}</span>')
        chip_html = "".join(chips[:12])

        n_stops_total = len({id(r[3]) for r in rows})
        first_t = _timed[0][1] if _timed else "—"
        last_t = _timed[-1][1] if _timed else "—"

        board = ""
        clock = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
        for m, dep, arr, b in rows:
            href = f"./{slug(o)}-to-{slug(dd)}"
            bname = (b.get("bus_name") or "").strip() or "Bus"
            operator = (b.get("operator") or "").strip()
            bt_raw = f"{b.get('bus_type') or ''} {operator} {bname}".lower()
            is_govt = any(k in bt_raw for k in ("gov", "sbstc", "nbstc", "wbtc", "cstc"))
            kind_cls = "bj-c-govt" if is_govt else "bj-c-pvt"
            ctag = (
                '<span class="bj-ctag bj-ctag-govt"><span class="label-en">Govt</span><span class="label-bn">সরকারি</span></span>'
                if is_govt
                else '<span class="bj-ctag bj-ctag-pvt"><span class="label-en">Pvt</span><span class="label-bn">বেসরকারি</span></span>'
            )
            if bname.lower() in ("bus", "bus service", "private", "sbstc", "nbstc", "wbtc") and operator and operator.lower() not in ("", "—", "private", "government"):
                op_line = esc(operator)
            else:
                op_line = esc(bname)
            if dep == "—":
                dep_html = f'{clock}<div class="depcol"><span class="no-time"><span class="label-en">Time N/A</span><span class="label-bn">সময় নেই</span></span></div>'
            else:
                arr_html = f'<small><span class="label-en">{esc(arr)} arr</span><span class="label-bn">{esc(arr)}</span></small>' if arr and arr != "—" else ""
                dep_html = f'{clock}<div class="depcol"><span class="dep-t">{esc(dep)}</span>{arr_html}</div>'
            route_sub = (
                f'<span class="label-en">{esc(dd)} <span class="rarr">→</span> {esc(o)}</span>'
                f'<span class="label-bn">{esc(bn_place(dd))} <span class="rarr">→</span> {esc(bn_place(o))}</span>'
            )
            board += (
                f'<a class="bus-row bj-c {kind_cls}" href="{href}">\n'
                f'  {ctag}\n'
                f'  <div class="dep">{dep_html}</div>\n'
                f'  <div class="bmid">\n'
                f'    <div class="op">{op_line}</div>\n'
                f'    <div class="broute-sub">{route_sub}</div>\n'
                f'  </div>\n'
                f'  <div class="bright"><span class="bchev" aria-hidden="true">›</span></div>\n'
                "</a>"
            )

        _rev_cand = f"{dd} to {o} Bus Time Table ({n_stops_total} Return Buses) | BusJatri"
        _rev_short = f"{dd} to {o} Bus Time Table ({n_stops_total} Buses) | BusJatri"
        if n_stops_total > 1 and len(_rev_cand) <= 62:
            title = _rev_cand
        elif n_stops_total > 1 and len(_rev_short) <= 62:
            title = _rev_short
        elif len(f"{dd} to {o} Return Bus Time Table | BusJatri") <= 62:
            title = f"{dd} to {o} Return Bus Time Table | BusJatri"
        else:
            title = f"{dd} to {o} Return Bus Timings | BusJatri"
        _bus_word = "return bus" if n_stops_total == 1 else "return buses"
        _desc_head = f"{dd} to {o} bus time table: {n_stops_total} {_bus_word}, first {first_t}, last {last_t}."
        desc = ""
        for _tail in ("View stoppages, timings & main service on BusJatri.", "Stoppages & timings on BusJatri.", "Stops & times."):
            _cand = f"{_desc_head} {_tail}"
            if len(_cand) <= 155:
                desc = _cand
                break
        if not desc:
            desc = _desc_head[:154].rsplit(" ", 1)[0].rstrip(" ,;:-&") + "."
        faq = [
            (f"What is the first bus from {dd} to {o}?", f"The first listed service departs {dd} at {first_t}."),
            (f"What is the last bus from {dd} to {o}?", f"The last listed service departs {dd} at {last_t}."),
            (f"How many buses run from {dd} to {o}?", f"{n_stops_total} return services are listed on this route."),
            (f"Which places does the {dd} to {o} bus pass through?", "The main stoppages are listed above."),
        ]
        rev_canonical = f"{BASE}/bus-time-table/{slug(dd)}-to-{slug(o)}"
        ld = json.dumps([
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Bus Timetable", "item": f"{BASE}/bus-time-table/"},
                    {"@type": "ListItem", "position": 3, "name": f"{dd} to {o}", "item": rev_canonical},
                ],
            },
        ], ensure_ascii=False)
        items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
        faq_visible = f'<div class="bj-faq"><h2>FAQs — {esc(dd)} to {esc(o)}</h2>{items}</div>'

        rev_buses = []
        rev_stops = []
        for m, dep, arr, b in rows:
            b_rev = {
                "bus_name": b.get("bus_name"),
                "operator": b.get("operator"),
                "bus_type": b.get("bus_type"),
                "departure_time": dep if dep and dep != "—" else "",
                "is_government": b.get("is_government"),
            }
            rev_buses.append(b_rev)
            if not rev_stops and b.get("stoppages"):
                rev_stops = [s.get("name") for s in reversed(b.get("stoppages") or []) if s.get("name")]
        about_rev = generate_about_route_html(dd, o, rev_buses, rev_stops)
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{"<meta name=\"robots\" content=\"noindex, follow\">" if n_stops_total <= 1 else ""}
<link rel="canonical" href="{BASE}/bus-time-table/{slug(dd)}-to-{slug(o)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/bus-time-table/{slug(dd)}-to-{slug(o)}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.bundle.css">
{HEAD_DARK}{GA4}<style>.bj-faq{{margin:26px 0 6px}}.bj-faq h2{{font-size:1.12rem;margin:0 0 10px}}.bj-faq details{{border:1px solid var(--line,#e5dcc7);border-radius:12px;padding:10px 14px;margin:8px 0;background:var(--surface,#fffcf4)}}.bj-faq summary{{cursor:pointer;font-weight:600;font-size:.92rem}}.bj-faq p{{margin:8px 0 0;font-size:.88rem;color:var(--ink-dim,#665)}}a.bus-row,a.bus-row:visited{{color:inherit;text-decoration:none}}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
{HEADER}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:720px">
<div class="crumbs"><a href="../">Home</a> › <a href="./">Bus Timetable</a> › <span>{esc(dd)} → {esc(o)}</span></div>
<div class="seo-hero">
  <h1>{esc(dd)} <span class="arr">→</span> {esc(o)}</h1>
  <p class="bn-sub">{esc(bn_place(dd))} থেকে {esc(bn_place(o))} বাসের সময়সূচী</p>
  {TRUST}<div class="stat-chips">
    <span class="schip">🚌 {n_stops_total} buses</span>
    <span class="schip hot">⏰ First {esc(first_t)}</span>
    <span class="schip">⏰ Last {esc(last_t)}</span>
  </div>
</div>
<section class="seo-section">
  <h3 class="section-title">Return Departures from {esc(dd)}</h3>
  {board}
  <p style="font-size:12.5px;color:var(--ink-dim,#665);margin:10px 2px">These are return timings of the {esc(o)} – {esc(dd)} services. Departure times can shift with season and traffic; confirm at the bus stand.</p>
</section>
<section class="seo-section">
  <h3 class="section-title">Via Stoppages</h3>
  <div class="chip-row">{chip_html}</div>
</section>
<section class="seo-section">
  <a class="rel-chip" href="{slug(o)}-to-{slug(dd)}">↩ {esc(o)} → {esc(dd)} (main service)</a>
</section>
{about_rev}
{faq_visible}
</main>
{FOOTER}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""
        if "--write" in sys.argv:
            out = ROOT / "bus-time-table" / f"{slug(dd)}-to-{slug(o)}.html"
            if out.exists() and "Route Quick Summary" in out.read_text(encoding="utf-8", errors="ignore"):
                continue
            out.write_text(page, encoding="utf-8")
            written.add(out.name)
            if n_stops_total >= 2:
                added_urls.append(f"{BASE}/bus-time-table/{slug(dd)}-to-{slug(o)}")
        pages += 1

    print(f"reverse route pages: {pages}")

    # cleanup: delete stale reverse pages from earlier runs
    if "--write" in sys.argv:
        fwd_slug = {f"{slug(o)}-to-{slug(dd)}" for (o, dd) in fwd}
        rev_slug = {f"{slug(dd)}-to-{slug(o)}" for (o, dd) in fwd if (dd, o) not in fwd}
        removed = 0
        for p in (ROOT / "bus-time-table").glob("*-to-*.html"):
            if "-via-" in p.name:
                continue
            base = p.name[:-5]
            if base in rev_slug and p.name not in written:
                if "Route Quick Summary" in p.read_text(encoding="utf-8", errors="ignore"):
                    continue
                p.unlink()
                removed += 1
        if removed:
            print(f"reverse cleanup: removed {removed} stale pages")

    if "--write" in sys.argv:
        _redir = set()
        if (ROOT / "_redirects").exists():
            for _ln in (ROOT / "_redirects").read_text(encoding="utf-8").splitlines():
                _ps = _ln.strip().split()
                if _ps and not _ps[0].startswith("#"):
                    _redir.add(BASE + _ps[0].rstrip("/").removesuffix(".html"))

        sm = ROOT / "sitemap.xml"
        s = sm.read_text(encoding="utf-8")
        s = re.sub(r"<url><loc>" + re.escape(BASE) + r"/bus-time-table/-to-</loc>.*?</url>\n?", "", s)
        _seen_rev = set()
        add_list = []
        for u in added_urls:
            if u in _seen_rev or u in _redir or f"<loc>{u}</loc>" in s:
                continue
            _seen_rev.add(u)
            add_list.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.6</priority></url>\n")
        if add_list:
            s = s.replace("</urlset>", "".join(add_list) + "</urlset>")
            sm.write_text(s, encoding="utf-8")
            print(f"sitemap: +{len(add_list)} reverse urls")

        def _is_noindex_or_redir(loc_url):
            if loc_url.rstrip("/") in _redir:
                return True
            if not loc_url.startswith(BASE + "/"):
                return False
            rel = loc_url[len(BASE) + 1:]
            fp = ROOT / (rel + "index.html" if rel.endswith("/") or not rel else rel + ".html")
            if not fp.exists():
                return True
            if 'content="noindex' in fp.read_text(encoding="utf-8", errors="ignore")[:2500].lower():
                return True
            return False

        _url_block_re = re.compile(r"\s*<url>\s*<loc>([^<]+)</loc>.*?</url>", re.S)
        for sm_name in ("sitemap.xml", "sitemap-city.xml", "sitemap-popular.xml"):
            smp = ROOT / sm_name
            if not smp.exists():
                continue
            sm_txt = smp.read_text(encoding="utf-8")
            pruned = [0]
            def _keep_url(m):
                if _is_noindex_or_redir(m.group(1)):
                    pruned[0] += 1
                    return ""
                return m.group(0)
            sm_new = _url_block_re.sub(_keep_url, sm_txt)
            sm_new = sm_new.replace("><url>", ">\n<url>").replace("</url><", "</url>\n<")
            if pruned[0]:
                smp.write_text(sm_new, encoding="utf-8")
                print(f"{sm_name}: pruned {pruned[0]} noindex/missing/redirected urls")


if __name__ == "__main__":
    main()
