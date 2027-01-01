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
MIN_INDEXABLE_BUSES = 10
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
    ".via-bkt{margin:18px 0 8px;font-size:.82rem;font-weight:700;color:var(--ink-dim,#665);"
    "border-bottom:1px solid var(--line,#e5dcc7);padding-bottom:4px;letter-spacing:.05em;text-transform:uppercase}\n"
    ".via-grid{display:grid;grid-template-columns:1fr;gap:8px}\n"
    "@media(min-width:760px){.via-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.via-grid .bus-row{margin-bottom:0;height:100%}}\n"
    ".via-search-box{display:flex;gap:8px;align-items:center;margin:10px 0 12px}\n"
    ".via-search-inp{flex:1;padding:11px 14px;border:1.5px solid var(--line-strong,#d8cfc0);border-radius:12px;"
    "background:var(--surface,#fffcf4);color:var(--ink,#211c16);font:inherit;font-size:14px;min-height:44px}\n"
    ".via-search-inp:focus{outline:none;border-color:var(--amber,#b8791f);box-shadow:0 0 0 3px var(--amber-soft,rgba(184,121,31,.14))}\n"
    ".via-clr-btn{padding:8px 13px;min-height:42px;border-radius:10px;border:1px solid var(--line-strong,#d8cfc0);"
    "background:var(--surface-2,#efe6d3);color:var(--ink-dim,#5e5645);font:700 12.5px inherit;cursor:pointer}\n"
    ".via-dest-bar{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}\n"
    ".via-dchip{background:var(--surface,#fffcf4);border:1px solid var(--line,#d8cfc0);border-radius:999px;"
    "padding:5px 12px;min-height:34px;font:600 12px inherit;color:var(--ink-dim,#5e5645);cursor:pointer}\n"
    ".via-dchip.on{background:var(--amber-soft,#f6e7c6);border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610);font-weight:700}\n"
    ".via-hubs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin:10px 0 4px}\n"
    "@media(min-width:720px){.via-hubs{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}}\n"
    ".via-hub-card{display:flex;flex-direction:column;gap:3px;padding:11px 13px;background:var(--surface,#fffcf4);"
    "border:1px solid var(--line,#d8cfc0);border-radius:12px;text-decoration:none;color:var(--ink,#211c16);"
    "transition:border-color .15s,transform .15s}\n"
    ".via-hub-card:hover{border-color:var(--amber,#b8791f);transform:translateY(-1px)}\n"
    ".via-hub-card strong{font-size:13.5px;font-weight:700;color:var(--ink,#211c16)}\n"
    ".via-hub-card span{font-size:11.5px;color:var(--ink-dim,#5e5645)}\n"
    "@media(max-width:759px){.bus-row .dep{font-variant-numeric:tabular-nums}}\n"
    ".bus-row .dep small{max-width:118px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    "[data-theme=\"dark\"]{--op-ink:#f4a498;--ink-deep:#f7f2e6}\n"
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

try:
    from components.icons import svg_icon
except Exception:
    try:
        from scripts.components.icons import svg_icon
    except Exception:
        def svg_icon(name, size=14, cls="bj-ic", style=""): return ""
from components.header import header_html
from components.footer import footer_html
HEADER = header_html()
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
    return '<span class="badge badge-priv">Pvt</span>'


def fmt_min(m):
    if m is None:
        return "—"
    h, mi = divmod(m, 60)
    ap = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{mi:02d} {ap}"


def is_city_freq_bus(b):
    """True only for city / metropolitan shuttle routes (WBTC/CSTC/Kolkata GTFS), not long rural routes."""
    src = (b.get("source") or "").lower()
    bt = (b.get("bus_type") or "").lower()
    op = (b.get("operator") or "").lower()
    bn = (b.get("bus_name") or "").strip()
    if any(k in src for k in ("kolkata-travel-router", "kolbusopedia", "wbbustime.in", "calcutta-transport", "india_gtfs", "wbtconline")):
        return True
    if "wbtc" in bt or "cstc" in bt or "wbtc" in op or "cstc" in op:
        return True
    if re.match(r"^(?:cstc|wbtc|ac|vs|s|e|eb|c|v|d|m|kb|dn|jm)[-\s]?\d+[a-z]?$|^\d{1,3}[a-z]?$", bn, re.I):
        return True
    return False


def no_time_label(b):
    """Kolkata/city shuttles run on frequency; rural/intercity missing slots show Time N/A honestly."""
    return "Freq." if is_city_freq_bus(b) else "N/A"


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
    est_badge = '<span class="est-tag" title="Estimated stop time based on route &amp; stops">Est.</span>' if is_est else ""
    bt_low = (b.get("bus_type") or "").lower()
    op_low = (b.get("operator") or "").lower()
    bn_low = (b.get("bus_name") or "").lower()
    is_govt = ("gov" in bt_low or "sbstc" in bt_low or "nbstc" in bt_low or "wbtc" in bt_low or "cstc" in bt_low or "sbstc" in op_low or "nbstc" in op_low or "wbtc" in op_low or "cstc" in op_low)
    is_ac = ("ac" in bt_low and "non" not in bt_low) or ("volvo" in bn_low)
    kind_attr = "govt" if is_govt else "priv"
    kind_cls = "bj-c-govt" if is_govt else "bj-c-pvt"
    ctag = (
        '<span class="bj-ctag bj-ctag-govt"><span class="label-en">Govt</span><span class="label-bn">সরকারি</span></span>'
        if is_govt
        else '<span class="bj-ctag bj-ctag-pvt"><span class="label-en">Pvt</span><span class="label-bn">বেসরকারি</span></span>'
    )
    ac_attr = "1" if is_ac else "0"
    min_attr = f' data-min="{m}"' if m is not None else ""
    to_attr = f' data-to="{esc(slug(towards))}"' if towards else ""
    clock_ic = '<svg class="bj-ic" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#bj-via-clk"/></svg>'
    time_disp = esc(t) if t not in {"Freq.", "N/A"} else (
        '<span class="label-en">Freq.</span><span class="label-bn">নিয়মিত</span>' if t == "Freq."
        else '<span class="label-en">Time N/A</span><span class="label-bn">সময় নেই</span>'
    )
    towards_lbl = (
        f'<span class="label-en">{esc(towards)}</span><span class="label-bn">{esc(bn_place(towards))}</span>'
        if bn_place(towards) != towards else esc(towards)
    )
    return (
        f'<a class="bus-row bj-c {kind_cls}" href="{href}"{rel_attr} data-kind="{kind_attr}" data-ac="{ac_attr}"{min_attr}{to_attr}>\n'
        f'  {ctag}\n'
        f'  <div class="dep">{clock_ic}<div class="depcol"><span class="dep-t">{time_disp}{est_badge}</span><small>→ {towards_lbl}</small></div></div>\n'
        f'  <div class="bmid">\n'
        f'    <div class="op">{op}</div>\n'
        f'    <div class="broute-sub">{esc(b.get("origin"))} <span class="rarr">→</span> {esc(b.get("destination"))}</div>\n'
        "  </div>\n"
        '  <span class="bchev" aria-hidden="true">›</span>\n'
        "</a>"
    )


def faq_block(stop, n_buses, first, last, dests, night, n_routes=0, op_mix_en=""):
    bn_stop = bn_place(stop)
    dests_txt = ", ".join(dests) if dests else ""
    bn_dests = ", ".join(bn_place(d) for d in dests) if dests else ""
    no_slot_msg = (
        f"Buses at {stop} run across {n_routes} route(s) ({op_mix_en}) on local frequency or unlisted slots. Check the bus cards above or ask at the stand."
        if n_routes else "Buses at this stop run on local frequency or unlisted slots."
    )
    no_slot_bn = (
        f"{bn_stop} স্টপেজে {bn_num(n_routes)}টি রুটে নিয়মিত বা আনুমানিক সময়ের বাস চলে। উপরের কার্ডে বিস্তারিত দেখুন।"
        if n_routes else "এই স্টপেজে লোকাল ফ্রিকোয়েন্সি বা আনুমানিক সময়ে বাস চলে।"
    )
    qs = [
        (
            f"How many buses pass through {stop}?",
            f"{n_buses} bus services stop at {stop}. Check the departure board above for timings at this stop.",
            f"{bn_stop} হয়ে কতগুলো বাস যায়?",
            f"{bn_stop} স্টপেজে মোট {bn_num(n_buses)}টি বাস থামে। উপরের বোর্ডে সময়সূচী দেখুন।",
        ),
        (
            f"What is the first bus from {stop}?",
            (f"The earliest listed service at {stop} is at {first[1]} ({first[3].get('bus_name')}) towards {first[2]}."
             if first else no_slot_msg),
            f"{bn_stop} থেকে প্রথম বাস কখন?",
            (f"{bn_stop} থেকে প্রথম তালিকাভুক্ত বাস {first[1]} ({first[3].get('bus_name')}), গন্তব্য {bn_place(first[2])}।"
             if first else no_slot_bn),
        ),
        (
            f"What is the last bus from {stop}?",
            (f"The last listed service at {stop} is at {last[1]} ({last[3].get('bus_name')}) towards {last[2]}."
             if last else no_slot_msg),
            f"{bn_stop} থেকে শেষ বাস কখন?",
            (f"{bn_stop} থেকে শেষ তালিকাভুক্ত বাস {last[1]} ({last[3].get('bus_name')}), গন্তব্য {bn_place(last[2])}।"
             if last else no_slot_bn),
        ),
        (
            f"Which places can I reach from {stop} by bus?",
            ("Direct buses from this stop head to " + dests_txt + "." if dests_txt
             else "Check the departure board above for destinations served from this stop."),
            f"{bn_stop} থেকে কোন কোন জায়গায় বাস যায়?",
            ("এই স্টপেজ থেকে সরাসরি বাস যায়: " + bn_dests + "।" if bn_dests
             else "এই স্টপেজ থেকে গন্তব্য জানতে উপরের বোর্ড দেখুন।"),
        ),
        (
            f"Is there a night bus at {stop}?",
            (f"Yes, buses stop at {stop} between 10 PM and 5 AM." if night
             else f"No night service is currently listed at {stop} between 10 PM and 5 AM."),
            f"{bn_stop} হয়ে রাতের বাস আছে কি?",
            (f"হ্যাঁ, {bn_stop} স্টপেজে রাত ১০টা থেকে ভোর ৫টার মধ্যে বাস আছে।" if night
             else f"বর্তমানে রাত ১০টা থেকে ভোর ৫টার মধ্যে {bn_stop} স্টপেজে কোনো বাস তালিকাভুক্ত নেই।"),
        ),
    ]
    ld = json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _, _ in qs]},
        ensure_ascii=False,
    )
    items = "".join(
        f'<details><summary><span class="label-en">{esc(q)}</span><span class="label-bn">{esc(qb)}</span></summary>'
        f'<p><span class="label-en">{esc(a)}</span><span class="label-bn">{esc(ab)}</span></p></details>'
        for q, a, qb, ab in qs
    )
    visible = (
        f'<div class="bj-faq"><h2><span class="label-en">FAQs: Buses via {esc(stop)}</span>'
        f'<span class="label-bn">সাধারণ প্রশ্নোত্তর: {esc(bn_stop)} বাস স্টপ</span></h2>{items}</div>'
    )
    return visible, ld


def stop_page(stop, e, route_pages, noindex_pages=None, nearest_rail=None):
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
            return ("other", "Frequency & Unscheduled Slots", "লোকাল ফ্রিকোয়েন্সি ও সময় অজানা")
        if m < 5 * 60:
            return ("em", "Early Morning (12 AM – 5 AM)", "ভোর (১২টা – ৫টা)")
        if m < 12 * 60:
            return ("morn", "Morning (5 AM – 12 PM)", "সকাল (৫টা – ১২টা)")
        if m < 17 * 60:
            return ("aft", "Afternoon (12 PM – 5 PM)", "দুপুর ও বিকেল (১২টা – ৫টা)")
        if m < 22 * 60:
            return ("eve", "Evening (5 PM – 10 PM)", "সন্ধ্যা (৫টা – ১০টা)")
        return ("night", "Late Night (10 PM – 12 AM)", "রাত (১০টা – ১২টা)")

    parts = []
    cur_key = None
    in_grid = False
    for r in shown:
        bkey, ben, bbn = bucket(r[0])
        if bkey != cur_key:
            if in_grid:
                parts.append("</div>")
            cur_key = bkey
            parts.append(
                f'<div class="via-bkt"><span class="label-en">{ben}</span><span class="label-bn">{bbn}</span></div>'
                '<div class="via-grid">'
            )
            in_grid = True
        parts.append(row_html(r, route_pages, noindex_pages))
    if in_grid:
        parts.append("</div>")
    board_rows_html = "".join(parts)

    # Counts for interactive filter pills (unique row badges across shown)
    shown_govt = sum(1 for r in shown if "Govt" in badge_for(r[3]))
    shown_priv = len(shown) - shown_govt
    shown_ac = sum(1 for r in shown if ("ac" in (r[3].get("bus_type") or "").lower() and "non" not in (r[3].get("bus_type") or "").lower()) or "volvo" in (r[3].get("bus_name") or "").lower())

    filter_pills = [
        f'<button type="button" class="bj-fchip on" data-fkind="all"><span class="label-en">All ({len(shown)})</span><span class="label-bn">সব ({bn_num(len(shown))})</span></button>'
    ]
    if shown_govt:
        filter_pills.append(f'<button type="button" class="bj-fchip" data-fkind="govt"><span class="label-en">Govt ({shown_govt})</span><span class="label-bn">সরকারি ({bn_num(shown_govt)})</span></button>')
    if shown_priv:
        filter_pills.append(f'<button type="button" class="bj-fchip" data-fkind="priv"><span class="label-en">Private ({shown_priv})</span><span class="label-bn">বেসরকারি ({bn_num(shown_priv)})</span></button>')
    if shown_ac:
        filter_pills.append(f'<button type="button" class="bj-fchip" data-fkind="ac">AC ({shown_ac})</button>')

    tools_html = ""
    if len(shown) >= 2:
        tools_html = (
            '<div class="bj-route-tools">'
            '<span class="bj-next-pill" id="bjViaNext" style="display:none"></span>'
            f'<div class="bj-filter-bar" role="group" aria-label="Filter buses">{"".join(filter_pills)}</div>'
            '</div>'
        )

    dest_bar_html = ""
    if len(top_dests) >= 2 and len(shown) > 6:
        d_chips = [
            '<button type="button" class="via-dchip on" data-dto="all"><span class="label-en">All Destinations</span><span class="label-bn">সব গন্তব্য</span></button>'
        ]
        for d in top_dests[:6]:
            d_chips.append(
                f'<button type="button" class="via-dchip" data-dto="{esc(slug(d))}">'
                f'<span class="label-en">{esc(d)}</span><span class="label-bn">{esc(bn_place(d))}</span></button>'
            )
        dest_bar_html = f'<div class="via-dest-bar" id="viaDestBar">{"".join(d_chips)}</div>'

    search_bar_html = ""
    if len(shown) > 10:
        search_bar_html = (
            '<div class="via-search-box">'
            '<input type="search" id="viaFilter" class="via-search-inp" '
            'data-ph-en="Search destination, route or bus name..." '
            'data-ph-bn="গন্তব্য, রুট বা বাসের নাম খুঁজুন..." '
            'placeholder="Search destination, route or bus name...">'
            '<button type="button" id="viaFilterClr" class="via-clr-btn" style="display:none">'
            '<span class="label-en">Clear</span><span class="label-bn">মুছুন</span></button>'
            '</div>'
        )

    more_btn_html = ""
    if len(shown) > 30:
        more_btn_html = (
            '<div id="viaMoreWrap" style="text-align:center;margin:14px 0">'
            '<button type="button" id="viaMoreBtn" style="background:var(--surface,#fffcf4);border:1.5px solid var(--amber,#b8791f);'
            'color:var(--amber-ink,#6b4610);border-radius:999px;padding:10px 20px;font:700 13px inherit;cursor:pointer;min-height:40px">'
            f'Show 30 more · {len(shown) - 30} left</button></div>'
        )

    board = (
        tools_html
        + dest_bar_html
        + search_bar_html
        + '<div id="viaRows">' + board_rows_html + '</div>'
        + '<div id="viaEmpty" style="display:none;margin:12px 0"></div>'
        + more_btn_html
    )
    if len(shown) >= 2:
        board += (
            '<script>(function(){'
            'var box=document.getElementById("viaRows");if(!box)return;'
            'var rows=Array.prototype.slice.call(box.querySelectorAll(".bus-row"));'
            'var bkts=Array.prototype.slice.call(box.querySelectorAll(".via-bkt"));'
            'var grids=Array.prototype.slice.call(box.querySelectorAll(".via-grid"));'
            'var inp=document.getElementById("viaFilter"),clr=document.getElementById("viaFilterClr");'
            'var btn=document.getElementById("viaMoreBtn"),wrap=document.getElementById("viaMoreWrap"),emptyEl=document.getElementById("viaEmpty");'
            'var fBtns=Array.prototype.slice.call(document.querySelectorAll(".bj-filter-bar .bj-fchip"));'
            'var dBtns=Array.prototype.slice.call(document.querySelectorAll("#viaDestBar .via-dchip"));'
            'var nextPill=document.getElementById("bjViaNext");'
            'var lim=rows.length>30?30:rows.length,fKind="all",fDto="all";'
            f'var stopName={json.dumps(stop)};'
            'function syncPh(){if(!inp)return;var bn=document.body&&document.body.classList.contains("lang-bn");inp.placeholder=bn?(inp.getAttribute("data-ph-bn")||inp.placeholder):(inp.getAttribute("data-ph-en")||inp.placeholder);}'
            'syncPh();document.addEventListener("click",function(e){if(e.target&&(e.target.id==="langEn"||e.target.id==="langBn"))setTimeout(syncPh,20);});'
            'if(nextPill){var d=new Date(),now=d.getHours()*60+d.getMinutes(),bestRow=null,bestDiff=9999;'
            'rows.forEach(function(r){var mv=r.getAttribute("data-min");if(mv==null||mv==="")return;var m=+mv,diff=m>=now?(m-now):(m+1440-now);if(diff<bestDiff){bestDiff=diff;bestRow=r;}});'
            'if(bestRow){bestRow.classList.add("bj-next-row");var bn=document.body&&document.body.classList.contains("lang-bn");'
            'var h=Math.floor(bestDiff/60),m=bestDiff%60,waitEn=bestDiff===0?"Departing now":(h?(h+"h "+m+"m"):(m+" min"));'
            'nextPill.innerHTML=\'<span class="label-en">Next bus: \'+waitEn+\'</span><span class="label-bn">পরবর্তী বাস: \'+waitEn+\'</span>\';nextPill.style.display="";}}'
            'function sync(){'
            'var q=(inp&&inp.value||"").toLowerCase().trim(),vis=0,matched=0,active=(!!q||fKind!=="all"||fDto!=="all");'
            'if(clr)clr.style.display=q?"":"none";'
            'rows.forEach(function(r){'
            'var okQ=!q||r.textContent.toLowerCase().indexOf(q)>-1;'
            'var okK=(fKind==="all")||(fKind==="ac"?r.getAttribute("data-ac")==="1":r.getAttribute("data-kind")===fKind);'
            'var okD=(fDto==="all")||(r.getAttribute("data-to")===fDto);'
            'var ok=okQ&&okK&&okD;if(ok)matched++;'
            'var show=ok&&(active||vis<lim);'
            'r.style.display=show?"":"none";if(show)vis++;'
            '});'
            'for(var gi=0;gi<grids.length;gi++){'
            'var g=grids[gi],b=bkts[gi],any=false;'
            'var ch=g.querySelectorAll(".bus-row");for(var ci=0;ci<ch.length;ci++){if(ch[ci].style.display!=="none"){any=true;break;}}'
            'g.style.display=any?"":"none";if(b)b.style.display=any?"":"none";}'
            'if(emptyEl){if(matched===0){emptyEl.style.display="";var msg=\'<p style="margin:0 0 10px;font-size:13.5px;color:var(--ink-dim)"><span class="label-en">No listed buses via \'+stopName+\' matched your filter.</span><span class="label-bn">এই স্টপেজে আপনার খোঁজা বাসটি তালিকায় পাওয়া যায়নি।</span></p>\';'
            'if(window.bjBuildSuggestHtml&&q){var sk=q+"|"+fKind+"|"+fDto;if(emptyEl.getAttribute("data-q")!==sk){emptyEl.setAttribute("data-q",sk);emptyEl.innerHTML=msg+window.bjBuildSuggestHtml({stop:stopName,route:"Via "+stopName+" ("+q+")"});if(window.bjBindSuggestForms)window.bjBindSuggestForms(emptyEl);}}else{emptyEl.innerHTML=msg;}}else{emptyEl.style.display="none";}}'
            'if(wrap&&btn){if(active||lim>=rows.length){wrap.style.display="none";}else{wrap.style.display="";btn.textContent="Show 30 more · "+(rows.length-lim)+" left";}}'
            '}'
            'sync();'
            'if(inp)inp.addEventListener("input",sync);'
            'if(clr&&inp)clr.addEventListener("click",function(){inp.value="";sync();inp.focus();});'
            'if(btn)btn.addEventListener("click",function(){lim+=30;sync();});'
            'fBtns.forEach(function(fb){fb.addEventListener("click",function(){fBtns.forEach(function(x){x.classList.remove("on");});fb.classList.add("on");fKind=fb.getAttribute("data-fkind")||"all";sync();});});'
            'dBtns.forEach(function(db){db.addEventListener("click",function(){dBtns.forEach(function(x){x.classList.remove("on");});db.classList.add("on");fDto=db.getAttribute("data-dto")||"all";sync();});});'
            '})();</script>'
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

    govt_n = sum(1 for _, b in {id(r[3]): r[3] for r in rows}.items() if "Govt" in badge_for(b))
    priv_n = max(0, n_buses - govt_n)
    top_dest_list = [d for d, _ in dests.most_common(4)]
    op_mix_en = (
        f"{govt_n} government and {priv_n} private services" if (govt_n and priv_n)
        else (f"{govt_n} government corporation services" if govt_n else f"{n_buses} private / regional bus services")
    )
    faq_visible, faq_ld = faq_block(stop, n_buses, first, last, top_dests, night, len(routes), op_mix_en)

    bus_ic = svg_icon("bus", 13)
    clk_ic = svg_icon("clock", 13)
    pin_ic = svg_icon("map-pin", 13)
    train_ic = svg_icon("train", 13)
    compass_ic = svg_icon("compass", 14)
    rail_chip = ""
    rail_note_en = ""
    if nearest_rail and nearest_rail.get("name") and (nearest_rail.get("km") is None or nearest_rail.get("km", 99) <= 20):
        rn = str(nearest_rail["name"]).title() if nearest_rail["name"].isupper() else str(nearest_rail["name"])
        rc = f" ({nearest_rail['code']})" if nearest_rail.get("code") else ""
        rkm = f" · ~{nearest_rail['km']} km" if nearest_rail.get("km") is not None else ""
        rkm_bn = f" · ~{bn_num(nearest_rail['km'])} কিমি" if nearest_rail.get("km") is not None else ""
        rail_chip = (
            f'<span class="schip">{train_ic} '
            f'<span class="label-en">Rail: {esc(rn)}{esc(rc)}{esc(rkm)}</span>'
            f'<span class="label-bn">নিকটতম রেল: {esc(rn)}{rkm_bn}</span></span>'
        )
        rail_note_en = f" Nearest railway station is {rn}{rc}{rkm}."
    if first and last:
        first_last_chips = (
            f'<span class="schip hot">{clk_ic} <span class="label-en">First</span><span class="label-bn">প্রথম</span> {esc(first[1])}</span>'
            f'<span class="schip">{clk_ic} <span class="label-en">Last</span><span class="label-bn">শেষ</span> {esc(last[1])}</span>'
        )
    else:
        first_last_chips = f'<span class="schip hot">{clk_ic} <span class="label-en">Frequency / Unscheduled</span><span class="label-bn">নিয়মিত / আনুমানিক সময়</span></span>'

    window_en = f"operating between {first[1]} and {last[1]}" if (first and last) else "running on local frequency or unscheduled slots"
    dest_en = f" Direct connections from {stop} reach {', '.join(top_dest_list)}." if top_dest_list else ""
    bn_stop = bn_place(stop)
    bn_routes_cnt = bn_num(len(routes))
    bn_buses_cnt = bn_num(n_buses)
    overview_html = (
        f'<section class="seo-section">'
        f'<div class="note"><span class="label-en"><strong>About {esc(stop)} bus stop:</strong> {esc(stop)} is served by {n_buses} listed bus services ({op_mix_en}) across {len(routes)} routes, {window_en}.{esc(dest_en)}{esc(rail_note_en)} Boarding times below show both outbound and return schedules where available.</span>'
        f'<span class="label-bn"><strong>{esc(bn_stop)} বাস স্টপ তথ্য:</strong> এই স্টপেজে {bn_routes_cnt}টি রুটে মোট {bn_buses_cnt}টি বাস চলাচল করে। যাত্রার আগে বোর্ডের সময় ও রুটের দিক যাচাই করুন।</span></div>'
        f'</section>'
    )


    crumb_ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Stops", "item": BASE + "/via/"},
        {"@type": "ListItem", "position": 3, "name": stop}
    ]})

    _t_xlong = f"Buses via {stop} Bus Time Table ({n_buses} Buses) | BusJatri"
    _t_long = f"Buses via {stop} Bus Time & Routes ({n_buses}) | BusJatri"
    _t_med = f"Buses via {stop} Bus Time & Routes | BusJatri"
    _t_short = f"Buses via {stop} Bus Time | BusJatri"
    _t_min = f"Buses via {stop} | BusJatri"
    title = next((t for t in (_t_xlong, _t_long, _t_med, _t_short, _t_min) if len(t) <= 60), _t_min)
    _td_en = ", ".join(top_dest_list[:3])
    _to_part = f" to {_td_en}" if _td_en else ""
    _win = f" First {first[1]}, last {last[1]}." if (first and last and first[1] != last[1]) else (f" At {first[1]}." if first else "")
    _desc_rich = f"Buses via {stop}: {n_buses} bus services across {len(routes)} routes{_to_part}.{_win} Stop timings & links on BusJatri."
    _desc_med = f"Buses via {stop}: {n_buses} bus services across {len(routes)} routes{_to_part}.{_win} Full timings on BusJatri."
    _desc_short = f"{n_buses} buses via {stop} across {len(routes)} routes{_to_part} with stop timings and destinations on BusJatri."
    desc = next((d for d in (_desc_rich, _desc_med, _desc_short) if len(d) <= 152), (_desc_short[:149].rsplit(" ", 1)[0].rstrip(" ,;:-&") + "."))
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
<svg aria-hidden="true" style="position:absolute;width:0;height:0;overflow:hidden"><symbol id="bj-via-clk" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol></svg>
{HEADER}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px">
<div class="crumbs"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="./"><span class="label-en">Stops</span><span class="label-bn">স্টপ</span></a> › <span><span class="label-en">Buses via {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} বাস স্টপ</span></span></div>
<div class="seo-hero">
  <h1><span class="label-en">Buses via <span class="arr">→</span> {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} <span class="arr">→</span> সব বাসের সময়সূচী</span></h1>
  <p class="bn-sub"><span class="label-en">All buses passing through {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} স্টপেজ হয়ে যাওয়া সব বাসের সময়সূচী</span></p>
  {TRUST}<div class="stat-chips">
    <span class="schip">{bus_ic} <span class="label-en">{n_buses} buses</span><span class="label-bn">{bn_buses_cnt}টি বাস</span></span>
    {first_last_chips}
    <span class="schip">{pin_ic} <span class="label-en">{len(dests)} destinations</span><span class="label-bn">{bn_num(len(dests))}টি গন্তব্য</span></span>
    {rail_chip}
  </div>
</div>
<section class="seo-section">
  <h2 class="section-title"><span class="label-en">Departures at {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} স্টপ থেকে বাস ছাড়ার সময়</span></h2>
  {board}
  {more_note}
</section>
{overview_html}
<section class="seo-section">
  <h2 class="section-title"><span class="label-en">Routes via {esc(stop)}</span><span class="label-bn">{esc(bn_stop)} হয়ে যাওয়া রুট</span></h2>
  <div class="chip-row hscroll">{''.join(chips)}</div>
</section>
<section class="seo-section">
  <a class="rel-chip" href="./">{compass_ic} <span class="label-en">Browse all stops A–Z</span><span class="label-bn">সব বাস স্টপ A–Z দেখুন</span></a>
</section>
{stay_partner_section(place=stop, page_kind="via", n_buses=n_buses)}
{faq_visible}
</main>
{FOOTER}
<script defer src="../js/lang.js"></script>
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""
    return s


def _is_noisy_typo_variant(stop, key, indexable_keys):
    """Hide obvious misspelled/noisy non-indexable duplicates from /via/ visual chips (files still stay on disk for zero 404s)."""
    if indexable_keys and key in indexable_keys:
        return False
    low = stop.lower().strip()
    if any(t in low for t in ("airpport", "hospitlal", "applo ", "alisa ", "alish ", "bbd.bagb")):
        return True
    if re.search(r'\bairport\b.*\b(1no|1 no|no\.?\s*3|gate no)\b', low):
        return True
    return False


def index_page(entries, indexable_keys=None, hub_stats=None, total_buses=0):
    hub_stats = hub_stats or {}
    visible_entries = [
        (stop, key) for stop, key in entries
        if not _is_noisy_typo_variant(stop, key, indexable_keys)
    ]
    letters = defaultdict(list)
    for stop, key in sorted(visible_entries):
        letters[stop[0].upper()].append((stop, key))
    nav = "".join(
        f'<a href="#{L}" style="font-weight:700;color:var(--amber);text-decoration:none;min-width:34px;min-height:34px;padding:4px 8px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px">{L}</a>'
        for L in sorted(letters)
    )
    sections = []
    for L in sorted(letters):
        chips = "".join(
            f'<a class="rel-chip via-idx-chip" href="{key}"' + ("" if (indexable_keys is None or key in indexable_keys) else ' rel="nofollow"') + f'>{esc(stop)}</a>'
            for stop, key in letters[L]
        )
        sections.append(
            f'<section class="seo-section via-idx-sec" id="{L}"><h3 class="section-title">{L}</h3>'
            f'<div class="chip-row">{chips}</div></section>'
        )

    # Top 16 Popular Major Bus Hubs
    pop_candidates = []
    for stop, key in visible_entries:
        if indexable_keys and key not in indexable_keys:
            continue
        nb, nr = hub_stats.get(key, (0, 0))
        if nb > 0:
            pop_candidates.append((nb, nr, stop, key))
    pop_candidates.sort(key=lambda x: (-x[0], x[2]))
    pop_cards = "".join(
        f'<a class="via-hub-card" href="{key}">'
        f'<strong><span class="label-en">{esc(stop)}</span><span class="label-bn">{esc(bn_place(stop))}</span></strong>'
        f'<span><span class="label-en">{nb} buses · {nr} routes</span><span class="label-bn">{bn_num(nb)} বাস · {bn_num(nr)} রুট</span></span>'
        '</a>'
        for nb, nr, stop, key in pop_candidates[:16]
    )

    pin_ic = svg_icon("map-pin", 13)
    bus_ic = svg_icon("bus", 13)
    clk_ic = svg_icon("clock", 13)
    idx_cnt = len(indexable_keys) if indexable_keys is not None else len(visible_entries)
    title = "West Bengal Bus Stops A–Z: Live Pass-Through Times | BusJatri"
    desc = f"Find passing SBSTC, NBSTC, WBTC & private buses across {len(visible_entries):,} West Bengal bus stops — Bankura, Burdwan, Midnapore, Siliguri & rural stands."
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
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px">
<div class="crumbs"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <span><span class="label-en">Stops A–Z</span><span class="label-bn">সব বাস স্টপ</span></span></div>
<div class="seo-hero">
  <h1><span class="label-en">All Bus Stops <span class="arr">A–Z</span></span><span class="label-bn">পশ্চিমবঙ্গের সব বাস স্টপ <span class="arr">A–Z</span></span></h1>
  <p class="bn-sub"><span class="label-en">Search or browse passing bus timings, first/last departures and routes across West Bengal stops</span><span class="label-bn">পশ্চিমবঙ্গের যেকোনো বাস স্টপেজ থেকে ছাড়া ও পৌঁছানোর সময়সূচী খুঁজুন</span></p>
  {TRUST}<div class="stat-chips">
    <span class="schip">{pin_ic} <span class="label-en">{len(visible_entries):,} bus stops</span><span class="label-bn">{bn_num(len(visible_entries))}টি বাস স্টপ</span></span>
    <span class="schip hot">{clk_ic} <span class="label-en">{idx_cnt:,} timed hubs</span><span class="label-bn">{bn_num(idx_cnt)}টি প্রধান হাব</span></span>
    <span class="schip">{bus_ic} <span class="label-en">{total_buses or 6475:,} buses covered</span><span class="label-bn">{bn_num(total_buses or 6475)}টি বাস</span></span>
  </div>
</div>
<section class="seo-section">
  <div class="via-search-box">
    <input type="search" id="viaIdxSearch" class="via-search-inp" data-ph-en="Search any bus stop (e.g. Durgapur, Kolaghat, Bankura)..." data-ph-bn="যেকোনো বাস স্টপের নাম লিখুন (যেমন দুর্গাপুর, কোলাঘাট)..." placeholder="Search any bus stop (e.g. Durgapur, Kolaghat, Bankura)...">
    <button type="button" id="viaIdxClr" class="via-clr-btn" style="display:none"><span class="label-en">Clear</span><span class="label-bn">মুছুন</span></button>
  </div>
  <p id="viaIdxStat" style="font-size:12.5px;color:var(--ink-dim);margin:0 2px;display:none"></p>
</section>
<section class="seo-section" id="viaPopHubs">
  <h2 class="section-title"><span class="label-en">Popular Bus Hubs</span><span class="label-bn">জনপ্রিয় বাস স্ট্যান্ড ও হাব</span></h2>
  <div class="via-hubs">{pop_cards}</div>
</section>
<section class="seo-section" id="viaAlphaNav" style="text-align:center;letter-spacing:1px">{nav}</section>
{''.join(sections)}
</main>
{FOOTER}
<script>(function(){{
var inp=document.getElementById("viaIdxSearch"),clr=document.getElementById("viaIdxClr"),stat=document.getElementById("viaIdxStat");
var pop=document.getElementById("viaPopHubs"),anav=document.getElementById("viaAlphaNav");
var secs=Array.prototype.slice.call(document.querySelectorAll(".via-idx-sec"));
var chips=Array.prototype.slice.call(document.querySelectorAll(".via-idx-chip"));
function syncPh(){{if(!inp)return;var bn=document.body&&document.body.classList.contains("lang-bn");inp.placeholder=bn?(inp.getAttribute("data-ph-bn")||inp.placeholder):(inp.getAttribute("data-ph-en")||inp.placeholder);}}
syncPh();document.addEventListener("click",function(e){{if(e.target&&(e.target.id==="langEn"||e.target.id==="langBn"))setTimeout(syncPh,20);}});
function run(){{
  var q=(inp&&inp.value||"").toLowerCase().trim(),shown=0;
  if(clr)clr.style.display=q?"":"none";
  if(pop)pop.style.display=q?"none":"";
  if(anav)anav.style.display=q?"none":"";
  chips.forEach(function(c){{var ok=!q||c.textContent.toLowerCase().indexOf(q)>-1;c.style.display=ok?"":"none";if(ok)shown++;}});
  secs.forEach(function(s){{if(!q){{s.style.display="";return;}}var ch=s.querySelectorAll(".via-idx-chip"),any=false;for(var i=0;i<ch.length;i++){{if(ch[i].style.display!=="none"){{any=true;break;}}}}s.style.display=any?"":"none";}});
  if(stat){{if(q){{stat.style.display="";stat.textContent=shown?("Showing "+shown+" matching stop"+(shown===1?"":"s")):"No bus stops matched that name; try a nearby town.";}}else{{stat.style.display="none";}}}}
}}
if(inp)inp.addEventListener("input",run);
if(clr&&inp)clr.addEventListener("click",function(){{inp.value="";run();inp.focus();}});
}})();</script>
<script defer src="../js/lang.js"></script>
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
    hub_stats = {}
    for key, e in idx.items():
        nb = len({id(r[3]) for r in e["rows"]})
        if nb >= MIN_BUSES:
            stop = e["display"].most_common(1)[0][0]
            entries.append((stop, key))
            nr = len({(r[3].get("origin"), r[3].get("destination")) for r in e["rows"]})
            hub_stats[key] = (nb, nr)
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
        rail_by_slug = {}
        for sk, sv in (data.get("stops") or {}).items():
            if isinstance(sv, dict) and sv.get("nearest_station"):
                rail_by_slug.setdefault(slug(sk), sv["nearest_station"])
        for stop, key in entries:
            nst = ((data.get("stops") or {}).get(stop) or {}).get("nearest_station") or rail_by_slug.get(key)
            page = stop_page(stop, idx[key], route_pages, noindex_pages, nearest_rail=nst)
            (via_dir / f"{key}.html").write_text(page, encoding="utf-8")
            written += 1
        (via_dir / "index.html").write_text(index_page(entries, indexable_via_keys, hub_stats=hub_stats, total_buses=len(buses)), encoding="utf-8")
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
    a_chip_re = re.compile(r'<a class="via-chip"([^>]*)href="(?:\.\./)?via/([^"#]+)"([^>]*)>')
    if not dry:
        for p in (ROOT / "bus-time-table").glob("*.html"):
            s = p.read_text(encoding="utf-8")
            s2 = s
            if "<span class=\"via-chip\"" in s2:
                def repl(m):
                    nonlocal linked
                    attrs, name = m.group(1), m.group(2).strip()
                    key = key_by_stop.get(name)
                    if not key:
                        return m.group(0)
                    linked += 1
                    rel_nf = ' rel="nofollow"' if (key not in indexable_via_keys and 'nofollow' not in attrs.lower()) else ''
                    return f'<a class="via-chip"{attrs} href="../via/{key}"{rel_nf}>{esc(name)}</a>'
                s2 = CHIP_RE.sub(repl, s2)
            if 'class="via-chip"' in s2:
                def repl_a(m):
                    a1, key, a2 = m.group(1), m.group(2).strip(), m.group(3)
                    all_a = (a1 + a2).lower()
                    if key not in indexable_via_keys and "nofollow" not in all_a:
                        return f'<a class="via-chip"{a1}href="../via/{key}"{a2} rel="nofollow">'
                    return m.group(0)
                s2 = a_chip_re.sub(repl_a, s2)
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
