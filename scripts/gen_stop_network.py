#!/usr/bin/env python3
"""BusJatri stop network ("jal") generator.

Builds the interconnected web between stoppages and routes:

1. via/<stop>.html hub pages - "Buses via <Stop>": a departure board of every
   bus that passes through the stop (time at stop + where it is headed),
   linking to the route pages. Generated for stops served by >= MIN_BUSES
   distinct buses.
2. via/index.html - A-Z directory of all stop hubs.
3. Route pages: plain-text via-chips become links to the stop hub pages.
4. sitemap.xml: via/ URLs appended (idempotent - previous via/ entries are
   replaced on each run).

Run after gen_seo_pages.py / finalize_pages.py (route pages must exist so
route links can be verified). Idempotent.
"""
import html
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
try:
    from scripts.content.route_content import bn_place, bn_num
except Exception:
    def bn_place(x): return str(x or "")
    def bn_num(x): return str(x)
from scripts.components.partner_links import stay_partner_section
MIN_BUSES = 2
MIN_INDEXABLE_BUSES = 5
MAX_ROWS = 1000
MAX_CHIPS = 80
TODAY = date.today().isoformat()
BASE = "https://busjatri.in"

GA4 = (
    "<!-- Google tag (gtag.js) - GA4 -->\n"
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

THEME_JS = (
    "<script>(function(){try{var b=document.getElementById(\"bjThemeBtn\");if(!b)return;"
    "if(localStorage.getItem(\"seo-theme\")===\"dark\"){document.body.classList.add(\"dark\");"
    "b.textContent=\"\\u2600\";}"
    "b.addEventListener(\"click\",function(){var d=document.body.classList.toggle(\"dark\");"
    "localStorage.setItem(\"seo-theme\",d?\"dark\":\"light\");b.textContent=d?\"\\u2600\":\"\\u25d0\";});"
    "}catch(e){}})();</script>"
)

TRUST = (
    '<div class="trust-note" role="note"><strong>Schedule data refreshed '
    + TODAY
    + '</strong> · Listed schedules can change; confirm with the operator before travel.</div>'
)

POLISH_CSS = (
    '<style id="busjatri-ux-polish">\n'
    ".trust-note{margin:12px 0;padding:10px 14px;border:1px solid color-mix(in srgb,var(--accent,#b8791f) 35%,transparent);"
    "border-radius:12px;background:color-mix(in srgb,var(--accent,#b8791f) 8%,transparent);"
    "color:var(--ink-dim,#665);font-size:.82rem;line-height:1.5}.trust-note strong{color:var(--ink,#222)}\n"
    "a.bus-row,a.bus-row:visited{color:inherit;text-decoration:none}\n"
    ".est-tag{display:inline-block;margin-left:5px;padding:1px 5px;border-radius:5px;font-size:.66rem;font-weight:700;"
    "letter-spacing:.03em;vertical-align:middle;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610)}\n"
    "@media(max-width:759px){.bus-row .dep{font-variant-numeric:tabular-nums;white-space:nowrap}}\n"
    "</style>"
)

HEADER = """<header class="header">
  <div class="container header-inner">
    <a href="../" class="logo" style="text-decoration:none;color:inherit">
      <img class="brand-logo" src="/logo.png" alt="BusJatri" width="30" height="30" style="width:30px;height:30px;border-radius:50%">


      Bus<span>Jatri</span>
    </a>
    <nav style="display:flex;gap:10px;align-items:center;font-size:13px">
      <a class="bj-navlink" href="../" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Home</a>
      <a class="bj-navlink" href="../bus-time-table/" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Routes</a>
      <a class="bj-navlink" href="./" style="color:var(--ink-dim);text-decoration:none;font-weight:600">Stops</a>
    <button id="bjThemeBtn" aria-label="Toggle dark mode" style="background:var(--surface,#fffcf4);border:1px solid var(--line,#ccc);border-radius:999px;padding:6px 12px;cursor:pointer;font-weight:600;color:var(--ink-dim,#665);font-size:13px;font-family:inherit;line-height:1.2;min-height:38px">◔</button>
</nav>
  </div>
</header>"""

from components.footer import footer_html
FOOTER = footer_html("../")


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")


def esc(value):
    return html.escape(str(value or ""), quote=True)


TIME_RE = re.compile(r"(\d{1,2}):(\d{2})\s*(AM|PM|am|pm|A\.M\.|P\.M\.)?")


def to_min(t):
    """Parse a display time to minutes-since-midnight; None if unparseable."""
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


def badge_for(bus):
    bt = (bus.get("bus_type") or "").lower()
    if "gov" in bt or "sbstc" in bt or "nbstc" in bt or "wbtc" in bt:
        return '<span class="badge badge-govt">Govt</span>'
    if "ac" in bt and "non" not in bt:
        return '<span class="badge badge-ac">AC</span>'
    return '<span class="badge badge-priv">Private</span>'


def fmt_min(m):
    if m is None:
        return "—"
    h, mi = divmod(m, 60)
    ap = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{mi:02d} {ap}"


def no_time_label(b):
    """City / frequency services have no fixed departure time - say so instead of a bare dash."""
    src = (b.get("source") or "").lower()
    bt = (b.get("bus_type") or "").lower()
    city = ("kolkata-travel-router" in src or "kolbusopedia" in src or "wbbustime" in src
            or "wbtc" in bt or len(b.get("stoppages") or []) >= 15)
    return "Freq." if city else "N/A"


def compute_stop_estimates():
    """Run js/bus-page.js bjBuildEstArray once via Node for 100% frontend Est. parity."""
    js_bus_page = ROOT / "js" / "bus-page.js"
    stop_pts = ROOT / "data" / "stop-points.json"
    bus_data = ROOT / "data" / "busjatri_data.json"
    if not (js_bus_page.exists() and stop_pts.exists() and bus_data.exists()):
        return {}
    node_code = (
        "const fs=require('fs'),vm=require('vm');"
        "const data=JSON.parse(fs.readFileSync('data/busjatri_data.json','utf8'));"
        "const rawPts=JSON.parse(fs.readFileSync('data/stop-points.json','utf8'));"
        "const pts={};"
        "if(Array.isArray(rawPts.s)){for(const r of rawPts.s){const k=String(r[0]||'').toLowerCase();if(k&&!pts[k])pts[k]={name:r[0],lat:r[1],lon:r[2],count:r[3]||1};}}"
        "else{const src=rawPts.byKey||rawPts;for(const[k,v]of Object.entries(src))pts[k.toLowerCase()]=v;}"
        "const ctx={window:{},document:undefined,console,Map,Set,Array,Object,Math,String,Number,JSON,RegExp};"
        "vm.createContext(ctx);vm.runInContext(fs.readFileSync('js/bus-page.js','utf8'),ctx);"
        "const out={};"
        "for(const b of data.buses){"
        "const sts=b.stoppages||[];if(!sts.length)continue;"
        "const up=ctx.bjBuildEstArray(sts,pts,'up_time',b.departure_time,b.arrival_time);"
        "const dn=ctx.bjBuildEstArray(sts,pts,'down_time',null,null);"
        "if(up.some(Boolean)||dn.some(Boolean))out[b.id]={u:up,d:dn};"
        "}"
        "process.stdout.write(JSON.stringify(out));"
    )
    try:
        res = subprocess.run(
            ["node", "-e", node_code],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        )
        return json.loads(res.stdout) if res.stdout else {}
    except Exception as ex:
        print(f"warn: Est. stop computation skipped ({ex})", file=sys.stderr)
        return {}


def build_index(buses, est_map=None):
    """slug(stop) -> {display Counter, rows: [ (min, time_str, towards, bus, is_est) ]}"""
    est_map = est_map or {}
    idx = defaultdict(lambda: {"display": Counter(), "rows": []})
    for b in buses:
        stops = b.get("stoppages") or []
        est_entry = est_map.get(b.get("id") or "", {})
        up_est = est_entry.get("u") or []
        dn_est = est_entry.get("d") or []
        if not stops:
            # origin/destination only bus: still index both ends
            stops = [{"name": b.get("origin"), "up_time": b.get("departure_time")},
                     {"name": b.get("destination"), "down_time": b.get("arrival_time")}]
            up_est = []
            dn_est = []
        for i_s, s in enumerate(stops):
            name = (s.get("name") or "").strip()
            if not name or name in {"—", "-"}:
                continue
            key = slug(name)
            if not key:
                continue
            e = idx[key]
            e["display"][name] += 1
            off_u = (s.get("up_time") or "").strip()
            off_d = (s.get("down_time") or "").strip()
            est_u = (up_est[i_s] if i_s < len(up_est) else None) or ""
            est_d = (dn_est[i_s] if i_s < len(dn_est) else None) or ""
            added = False
            if off_u:
                e["rows"].append((to_min(off_u), off_u, b.get("destination"), b, False))
                added = True
            elif est_u:
                e["rows"].append((to_min(est_u), est_u, b.get("destination"), b, True))
                added = True
            if off_d:
                e["rows"].append((to_min(off_d), off_d, b.get("origin"), b, False))
                added = True
            elif est_d:
                e["rows"].append((to_min(est_d), est_d, b.get("origin"), b, True))
                added = True
            if not added:
                e["rows"].append((None, no_time_label(b), b.get("destination"), b, False))
    return idx


def route_href(o, d, route_pages):
    fn = f"{slug(o)}-to-{slug(d)}.html"
    if fn in route_pages:
        return f"../bus-time-table/{fn[:-5]}"
    return None


def row_html(row, route_pages, noindex_pages=None):
    m, t, towards, b = row[:4]
    is_est = row[4] if len(row) > 4 else False
    fn = f"{slug(b.get('origin'))}-to-{slug(b.get('destination'))}.html"
    if noindex_pages and fn in noindex_pages:
        href = "../#/bus/" + str(b.get("id") or "")
        rel_attr = ''
    else:
        href = f"../bus-time-table/{fn[:-5]}" if fn in route_pages else ("/../#/bus/" + str(b.get("id") or ""))
        if href.startswith("/../"):
            href = "../" + href[4:]
        rel_attr = ''
    n_stops = len(b.get("stoppages") or []) or b.get("total_stoppages") or 0
    op = esc(b.get("bus_name") or b.get("operator") or "Bus")
    if b.get("operator") and b.get("operator") not in {"—", ""} and (b.get("bus_name") or "").lower() != (b.get("operator") or "").lower():
        op += " · " + esc(b.get("operator"))
    est_badge = '<span class="est-tag" title="Estimated stop time based on route &amp; stops">Est.</span>' if is_est else ""
    return (
        f'<a class="bus-row" href="{href}"{rel_attr}>\n'
        f'  <div class="dep">{esc(t)}{est_badge}<small>→ {esc(towards)}</small></div>\n'
        f'  <div class="bmid">\n'
        f'    <div class="op">{op}</div>\n'
        f'    <div class="mrow"><span>{esc(b.get("origin"))} → {esc(b.get("destination"))}</span>'
        f"<span>{n_stops} stops</span></div>\n"
        "  </div>\n"
        f"  {badge_for(b)}\n"
        "</a>"
    )


def faq_block(stop, n_buses, first, last, dests, night):
    qs = [
        (f"How many buses pass through {stop}?",
         f"{n_buses} bus services stop at {stop}. Check the departure board above for timings at this stop."),
        (f"What is the first bus from {stop}?",
         (f"The earliest listed service at {stop} is {first[1]} ({first[3].get('bus_name')}) towards {first[2]}."
          if first else "Timings at this stop are still being collected.")),
        (f"What is the last bus from {stop}?",
         (f"The last listed service at {stop} is {last[1]} ({last[3].get('bus_name')}) towards {last[2]}."
          if last else "Timings at this stop are still being collected.")),
        (f"Which places can I reach from {stop} by bus?",
         ("Direct buses from this stop head to " + ", ".join(dests) + "." if dests
          else "Check the departure board above for destinations served from this stop.")),
        (f"Is there a night bus at {stop}?",
         (f"Yes — services are listed at {stop} between 10 PM and 5 AM." if night
          else f"No night service is currently listed at {stop} in the 10 PM – 5 AM window.")),
    ]
    ld = json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]},
        ensure_ascii=False,
    )
    items = "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in qs
    )
    visible = f'<div class="bj-faq"><h2>FAQs — buses via {esc(stop)}</h2>{items}</div>'
    return visible, ld


def stop_page(stop, e, route_pages, noindex_pages=None):
    rows = [r for r in e["rows"] if r[0] is not None] + [r for r in e["rows"] if r[0] is None]
    rows.sort(key=lambda r: (r[0] if r[0] is not None else 9999, str(r[3].get("bus_name") or "")))
    n_buses = len({id(r[3]) for r in e["rows"]})
    times = [r[0] for r in e["rows"] if r[0] is not None]
    first = min((r for r in e["rows"] if r[0] is not None), key=lambda r: r[0], default=None)
    last = max((r for r in e["rows"] if r[0] is not None), key=lambda r: r[0], default=None)
    night = any(r[0] is not None and (r[0] >= 22 * 60 or r[0] < 5 * 60) for r in e["rows"])
    dests = Counter()
    for r in e["rows"]:
        if r[2]:
            dests[r[2]] += 1
    for self_name in list(dests):
        if slug(self_name) == slug(stop):
            del dests[self_name]
    top_dests = [d for d, _ in dests.most_common(8)]

    shown = rows[:MAX_ROWS]
    more = len(rows) - len(shown)

    def bucket(m):
        if m is None:
            return None
        if m < 5 * 60:
            return "Early Morning"
        if m < 12 * 60:
            return "Morning"
        if m < 17 * 60:
            return "Afternoon"
        if m < 22 * 60:
            return "Evening"
        return "Late Night"

    parts = []
    cur_bucket = None
    for r in shown:
        bkt = bucket(r[0])
        if bkt and bkt != cur_bucket:
            cur_bucket = bkt
            parts.append(
                '<div class="via-bkt" style="margin:20px 0 8px;font-size:.85rem;font-weight:700;color:var(--ink-dim,#665);'
                'border-bottom:1px solid var(--line,#e5dcc7);padding-bottom:4px;letter-spacing:.5px">'
                + bkt.upper() + "</div>"
            )
        parts.append(row_html(r, route_pages, noindex_pages))
    board = "".join(parts)
    if len(shown) > 30:
        board = (
            '<div style="display:flex;gap:8px;align-items:center;margin:8px 0 12px">'
            '<input type="search" id="viaFilter" placeholder="Filter by destination or bus..." '
            'style="flex:1;padding:10px 12px;border:1px solid var(--line-strong,#d8cfc0);border-radius:10px;'
            'background:var(--surface,#fffcf4);color:var(--ink,#211c16);font:inherit;font-size:14px">'
            '</div>'
            '<div id="viaRows">' + board + '</div>'
            '<div id="viaEmpty" style="display:none;margin:12px 0"></div>'
            '<div id="viaMoreWrap" style="text-align:center;margin:12px 0">'
            '<button type="button" id="viaMoreBtn" style="background:var(--surface,#fffcf4);border:1px solid var(--amber,#b8791f);'
            'color:var(--amber-ink,#6b4610);border-radius:999px;padding:9px 18px;font:700 13px inherit;cursor:pointer;min-height:38px">'
            f'Show 30 more · {len(shown) - 30} left</button></div>'
            '<script>(function(){var box=document.getElementById("viaRows"),inp=document.getElementById("viaFilter"),btn=document.getElementById("viaMoreBtn"),wrap=document.getElementById("viaMoreWrap"),emptyEl=document.getElementById("viaEmpty");'
            'if(!box)return;var rows=Array.prototype.slice.call(box.querySelectorAll(".bus-row")),bkts=Array.prototype.slice.call(box.querySelectorAll(".via-bkt")),lim=30;'
            f'var stopName={json.dumps(stop)};'
            'function sync(){var q=(inp&&inp.value||"").toLowerCase().trim(),vis=0;rows.forEach(function(r){var ok=!q||r.textContent.toLowerCase().indexOf(q)>-1;var show=ok&&(q||vis<lim);r.style.display=show?"":"none";if(ok)vis++;});'
            'bkts.forEach(function(b){if(q){b.style.display="none";return;}var n=b.nextElementSibling,any=false;while(n&&!n.classList.contains("via-bkt")){if(n.classList.contains("bus-row")&&n.style.display!=="none"){any=true;break;}n=n.nextElementSibling;}b.style.display=any?"":"none";});'
            'if(emptyEl){if(q&&!vis){emptyEl.style.display="";var msg=\'<p style="margin:0 0 10px;font-size:13.5px;color:var(--ink-dim)"><span class="label-en">No listed buses via \'+stopName+\' matched your filter.</span><span class="label-bn">এই স্টপেজে আপনার খোঁজা বাসটি তালিকায় পাওয়া যায়নি।</span></p>\';if(window.bjBuildSuggestHtml){if(emptyEl.getAttribute("data-q")!==q){emptyEl.setAttribute("data-q",q);emptyEl.innerHTML=msg+window.bjBuildSuggestHtml({stop:stopName,route:"Via "+stopName+" ("+q+")"});if(window.bjBindSuggestForms)window.bjBindSuggestForms(emptyEl);}}else{emptyEl.innerHTML=msg;}}else{emptyEl.style.display="none";}}'
            'if(wrap&&btn){if(q||lim>=rows.length){wrap.style.display="none";}else{wrap.style.display="";btn.textContent="Show 30 more · "+(rows.length-lim)+" left";}}}'
            'sync();if(inp)inp.addEventListener("input",sync);if(btn)btn.addEventListener("click",function(){lim+=30;sync();});})();</script>'
        )
    more_note = f'<p style="font-size:13px;color:var(--ink-dim);margin:8px 2px">Showing first {MAX_ROWS} of {len(rows)} departures.</p>' if more > 0 else ""

    routes = Counter()
    for r in e["rows"]:
        b = r[3]
        routes[(b.get("origin"), b.get("destination"))] += 1
    chips = []
    for (o, d), c in sorted(routes.items(), key=lambda x: -x[1])[:MAX_CHIPS]:
        fn_c = f"{slug(o)}-to-{slug(d)}.html"
        is_no = bool(noindex_pages and fn_c in noindex_pages)
        href = f"../bus-time-table/{fn_c[:-5]}" if (fn_c in route_pages and not is_no) else None
        label = f"{esc(o)} → {esc(d)} ({c})" if c > 1 else f"{esc(o)} → {esc(d)}"
        if href:
            chips.append(f'<a class="rel-chip" href="{href}">{label}</a>')
        else:
            chips.append(f'<span class="rel-chip">{label}</span>')

    faq_visible, faq_ld = faq_block(stop, n_buses, first, last, top_dests, night)

    if first and last:
        first_last_chips = (
            f'<span class="schip hot">⏰ First {esc(first[1])}</span>'
            f'<span class="schip">⏰ Last {esc(last[1])}</span>'
        )
    else:
        first_last_chips = '<span class="schip hot">⏰ Runs on frequency</span>'

    govt_n = sum(1 for _, b in {id(r[3]): r[3] for r in rows}.items() if "Govt" in badge_for(b))
    priv_n = max(0, n_buses - govt_n)
    top_dest_list = [d for d, _ in dests.most_common(4)]
    op_mix_en = (
        f"{govt_n} government and {priv_n} private services" if (govt_n and priv_n)
        else (f"{govt_n} government corporation services" if govt_n else f"{n_buses} private / regional bus services")
    )
    window_en = f"operating between {first[1]} and {last[1]}" if (first and last) else "running on local frequency or unscheduled slots"
    dest_en = f" Direct connections from {stop} reach {', '.join(top_dest_list)}." if top_dest_list else ""
    bn_stop = bn_place(stop)
    bn_routes_cnt = bn_num(len(routes))
    bn_buses_cnt = bn_num(n_buses)
    overview_html = (
        f'<section class="seo-section">'
        f'<div class="note"><span class="label-en"><strong>About {esc(stop)} bus stop:</strong> {esc(stop)} is served by {n_buses} listed bus services ({op_mix_en}) across {len(routes)} routes, {window_en}.{esc(dest_en)} Boarding times below show both outbound and return schedules where available.</span>'
        f'<span class="label-bn"><strong>{esc(bn_stop)} বাস স্টপ তথ্য:</strong> এই স্টপেজে {bn_routes_cnt}টি রুটে মোট {bn_buses_cnt}টি বাস চলাচল করে। যাত্রার আগে বোর্ডের সময় ও রুটের দিক যাচাই করুন।</span></div>'
        f'</section>'
    )


    crumb_ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Stops", "item": BASE + "/via/"},
        {"@type": "ListItem", "position": 3, "name": stop}
    ]})

    _t_long = f"Buses via {stop} — Timings & Routes | BusJatri"
    _t_med = f"Buses via {stop} · Timings | BusJatri"
    _t_short = f"Buses via {stop} | BusJatri"
    title = _t_long if len(_t_long) <= 62 else (_t_med if len(_t_med) <= 62 else _t_short)
    _desc_long = f"All buses passing through {stop}: {n_buses} bus services across {len(routes)} routes with stop timings in West Bengal. Timetable on BusJatri."
    _desc_short = f"{n_buses} buses via {stop} across {len(routes)} routes with stop timings on BusJatri."
    desc = _desc_long if len(_desc_long) <= 155 else (_desc_short if len(_desc_short) <= 155 else (_desc_short[:154].rsplit(" ", 1)[0].rstrip(" ,;:-&") + "."))
    is_indexable = (n_buses >= MIN_INDEXABLE_BUSES and len(times) > 0)
    s = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{"" if is_indexable else '<meta name="robots" content="noindex, follow">'}
<link rel="canonical" href="{BASE}/via/{slug(stop)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/via/{slug(stop)}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.bundle.css">
{HEAD_DARK}{GA4}<style>.bj-faq{{margin:26px 0 6px}}.bj-faq h2{{font-size:1.12rem;margin:0 0 10px}}.bj-faq details{{border:1px solid var(--line,#e5dcc7);border-radius:12px;padding:10px 14px;margin:8px 0;background:var(--surface,#fffcf4)}}.bj-faq summary{{cursor:pointer;font-weight:600;font-size:.92rem}}.bj-faq p{{margin:8px 0 0;font-size:.88rem;color:var(--ink-dim,#665)}}</style>
{POLISH_CSS}
<script type="application/ld+json">{crumb_ld}</script>
<script type="application/ld+json">{faq_ld}</script>
</head>
<body>
{HEADER}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:720px">
<div class="crumbs"><a href="../">Home</a> › <a href="./">Stops</a> › <span>Buses via {esc(stop)}</span></div>
<div class="seo-hero">
  <h1>Buses via <span class="arr">→</span> {esc(stop)}</h1>
  <p class="bn-sub"><span class="label-en">All buses passing through {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} স্টপেজ হয়ে যাওয়া সব বাসের সময়সূচী</span></p>
  {TRUST}<div class="stat-chips">
    <span class="schip">🚘 {n_buses} buses</span>
    {first_last_chips}
    <span class="schip">📍 {len(dests)} destinations</span>
  </div>
</div>
{overview_html}
<section class="seo-section">
  <h2 class="section-title">Departures at {esc(stop)}</h2>
  {board}
  {more_note}
</section>
<section class="seo-section">
  <h2 class="section-title">Routes via {esc(stop)}</h2>
  <div class="chip-row hscroll">{''.join(chips)}</div>
</section>
<section class="seo-section">
  <a class="rel-chip" href="./">📚 Browse all stops A–Z</a>
</section>
{stay_partner_section(place=stop, page_kind="via", n_buses=n_buses)}
{faq_visible}
</main>
{FOOTER}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""
    return s


def index_page(entries, indexable_keys=None):
    letters = defaultdict(list)
    for stop, key in sorted(entries):
        letters[stop[0].upper()].append((stop, key))
    nav = "".join(
        f'<a href="#{L}" style="font-weight:700;color:var(--amber);text-decoration:none;min-width:34px;min-height:34px;padding:4px 8px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px">{L}</a>'
        for L in sorted(letters)
    )
    sections = []
    for L in sorted(letters):
        chips = "".join(
            f'<a class="rel-chip" href="{key}"' + ("" if (indexable_keys is None or key in indexable_keys) else ' rel="nofollow"') + f'>{esc(stop)}</a>'
            for stop, key in letters[L]
        )
        sections.append(
            f'<section class="seo-section" id="{L}"><h3 class="section-title">{L}</h3>'
            f'<div class="chip-row">{chips}</div></section>'
        )
    title = "West Bengal Bus Stops A–Z — First & Last Timings | BusJatri"
    desc = f"Check passing SBSTC, NBSTC, WBTC & private buses at {len(entries):,} West Bengal bus stops (A–Z) with first-last timings & routes on BusJatri."
    idx_schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "name": title, "url": f"{BASE}/via/", "description": desc},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                {"@type": "ListItem", "position": 2, "name": "Stops A–Z", "item": f"{BASE}/via/"},
            ]},
        ],
    }, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/via/">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/via/">
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/og-image.png">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.bundle.css">
{HEAD_DARK}{GA4}{POLISH_CSS}
<script type="application/ld+json">{idx_schema}</script>
</head>
<body>
{HEADER}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:720px">
<div class="crumbs"><a href="../">Home</a> › <span>Stops A–Z</span></div>
<div class="seo-hero">
  <h1>All Bus Stops <span class="arr">A–Z</span></h1>
  <p class="bn-sub"><span class="label-en">Every listed stop with departure boards across West Bengal</span><span class="label-bn">সব স্টপেজ — প্রতিটি স্টপ থেকে বাসের সময়সূচী</span></p>
  {TRUST}<div class="stat-chips">
    <span class="schip">📍 {len(entries)} stops</span>
    <span class="schip hot">🚘 {sum(1 for _ in entries)} hub pages</span>
  </div>
</div>
<section class="seo-section" style="text-align:center;letter-spacing:1px">{nav}</section>
{''.join(sections)}
</main>
{FOOTER}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""


CHIP_RE = re.compile(r'<span class="via-chip"([^>]*)>([^<]+)</span>')


def main():
    data = json.loads((ROOT / "data" / "busjatri_data.json").read_text(encoding="utf-8"))
    buses = data["buses"]

    route_pages = set()
    noindex_pages = set()
    for p in (ROOT / "bus-time-table").glob("*.html"):
        route_pages.add(p.name)
        if 'content="noindex' in p.read_text(encoding="utf-8", errors="ignore")[:2500].lower():
            noindex_pages.add(p.name)

    est_map = compute_stop_estimates()
    idx = build_index(buses, est_map=est_map)

    via_dir = ROOT / "via"
    via_dir.mkdir(exist_ok=True)

    # keep only stops with >= MIN_BUSES distinct buses; index stops with >= MIN_INDEXABLE_BUSES and >=1 timed bus
    entries = []
    indexable_via_keys = set()
    for key, e in idx.items():
        nb = len({id(r[3]) for r in e["rows"]})
        if nb >= MIN_BUSES:
            stop = e["display"].most_common(1)[0][0]
            entries.append((stop, key))
            has_timed = any(r[0] is not None for r in e["rows"])
            if nb >= MIN_INDEXABLE_BUSES and has_timed:
                indexable_via_keys.add(key)
    entries.sort()

    import sys
    dry = "--write" not in sys.argv
    written = 0
    active_stems = {key for _, key in entries}
    stale_removed = 0
    if not dry:
        for p in via_dir.glob("*.html"):
            if p.stem != "index" and p.stem not in active_stems:
                p.unlink()
                stale_removed += 1
        for stop, key in entries:
            page = stop_page(stop, idx[key], route_pages, noindex_pages)
            (via_dir / f"{key}.html").write_text(page, encoding="utf-8")
            written += 1
        (via_dir / "index.html").write_text(index_page(entries, indexable_via_keys), encoding="utf-8")
    print(f"stop hubs: {written} pages (indexable >={MIN_INDEXABLE_BUSES} timed buses: {len(indexable_via_keys)}, noindex: {written - len(indexable_via_keys)}, stale_removed: {stale_removed})")

    # --- linkify via-chips on route pages ---
    key_by_stop = {}
    for stop, key in entries:
        key_by_stop[stop] = key
    # also allow variants of the display name to map to the same hub
    for key, e in idx.items():
        if key in active_stems:
            for name in e["display"]:
                key_by_stop.setdefault(name, key)

    linked = 0
    if not dry:
        for p in (ROOT / "bus-time-table").glob("*.html"):
            s = p.read_text(encoding="utf-8")
            if "<span class=\"via-chip\"" not in s:
                continue

            def repl(m):
                nonlocal linked
                attrs, name = m.group(1), m.group(2).strip()
                key = key_by_stop.get(name)
                if not key:
                    return m.group(0)
                linked += 1
                return (f'<a class="via-chip"{attrs} href="../via/{key}">{esc(name)}</a>')

            s2 = CHIP_RE.sub(repl, s)
            if s2 != s:
                p.write_text(s2, encoding="utf-8")
    print(f"via-chips linked on route pages: {linked}")

    # --- sitemap (avoid duplicating URLs already in sibling sitemaps) ---
    if not dry:
        sm = ROOT / "sitemap.xml"
        s = sm.read_text(encoding="utf-8")
        s = re.sub(r"<url><loc>" + re.escape(BASE) + r"/via/[^<]*</loc>.*?</url>\n?", "", s)
        # Strip any <=2-bus noindex via URLs from sitemap-via.xml too
        sv = ROOT / "sitemap-via.xml"
        if sv.exists():
            sv_txt = sv.read_text(encoding="utf-8")
            sv_txt = re.sub(
                r"<url><loc>" + re.escape(BASE) + r"/via/([^<]+)</loc>.*?</url>\n?",
                lambda m: m.group(0) if m.group(1) in indexable_via_keys else "",
                sv_txt,
            )
            sv.write_text(sv_txt, encoding="utf-8")
        sibling_locs = set()
        for sib in ("sitemap-via.xml", "sitemap-city.xml", "sitemap-popular.xml", "sitemap-extra.xml"):
            sp = ROOT / sib
            if sp.exists():
                sibling_locs.update(re.findall(r"<loc>([^<]+)</loc>", sp.read_text(encoding="utf-8")))
        add_via = []
        for _, key in entries:
            if key not in indexable_via_keys:
                continue
            u = f"{BASE}/via/{key}"
            if u not in sibling_locs and f"<loc>{u}</loc>" not in s:
                sibling_locs.add(u)
                add_via.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.6</priority></url>\n")
        u_idx = f"{BASE}/via/"
        if u_idx not in sibling_locs and f"<loc>{u_idx}</loc>" not in s:
            add_via.append(f"<url><loc>{u_idx}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>\n")
        s = s.replace("</urlset>", "".join(add_via) + "</urlset>")
        sm.write_text(s, encoding="utf-8")
        print(f"sitemap updated: +{len(add_via)} unique via URLs")

    # --- bus-time-table index: now renders bilingual Stops link cleanly inside gen_seo_pages.py ---


if __name__ == "__main__":
    main()
