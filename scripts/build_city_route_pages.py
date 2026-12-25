#!/usr/bin/env python3
"""Kolkata CITY route pages — unified design for CSTC (with times) + private (stops only).

Design: hero (bidirectional) + direction switch + compact vertical trips with
click-drop-down (times) OR stops-only list (no time). Dark toggle, breadcrumb
(Home / Kolkata City Bus / Route), popular routes interlinked, FAQ + About.
Idempotent; run AFTER gen_seo_pages.py.
"""
from city_route_lib import *
from components.footer import footer_html
from components.header import header_html
import json, os, re, html

def header():
    """Canonical site header shared across all BusJatri pages."""
    return header_html()

GA4_SNIPPET = (
    '<!-- Google tag (gtag.js) - GA4 -->\n'
    '<script async src="https://www.googletagmanager.com/gtag/js?id=G-L4E3D1YX9X"></script>\n'
    '<script>\n'
    '  window.dataLayer = window.dataLayer || [];\n'
    '  function gtag(){dataLayer.push(arguments);}\n'
    '  try{\n'
    "    var _c=localStorage.getItem('bj-consent');\n"
    "    gtag('consent','default',{analytics_storage:_c==='accepted'?'granted':'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});\n"
    "    if(_c==='rejected')window['ga-disable-G-L4E3D1YX9X']=true;\n"
    '  }catch(e){}\n'
    "  gtag('js', new Date());\n"
    "  gtag('config', 'G-L4E3D1YX9X');\n"
    '</script>'
)


def shell(title, desc, canonical, body, jsonld, robots=None):
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))}</script>' if jsonld else ''
    rob = f'<meta name="robots" content="{robots}">' if robots else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{rob}<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="BusJatri"><meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="icon" type="image/png" sizes="48x48" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="stylesheet" href="../css/seo.bundle.css"><link rel="stylesheet" href="../css/cstc-city.css?v=city20261006">
<script>(function(){{try{{var t=localStorage.getItem('bj-theme')||localStorage.getItem('seo-theme');if(t==='dark'||(!t&&window.matchMedia&&window.matchMedia('(prefers-color-scheme:dark)').matches))document.documentElement.setAttribute('data-theme','dark');}}catch(e){{}}}})();</script>
{CSS}{ld}{GA4_SNIPPET}</head><body>{header()}<main class="container seo-main">{body}</main>
{footer_html("../")}
<script>function sw(i,b){{document.querySelectorAll('.dswitch button').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');document.querySelectorAll('.dpanel').forEach(function(p){{p.classList.toggle('on',+p.dataset.dir===i)}});}}
function _esc(s){{return String(s||'').replace(/[&<>"']/g,function(c){{return({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]}})}}
function _fmt12(m){{var h=Math.floor(m/60),mi=m%60,ap=(h%24)<12?'AM':'PM';h=h%12||12;return h+':'+(mi<10?'0':'')+mi+' '+ap}}
function pick(el){{var o=el.classList.contains('open');document.querySelectorAll('.trip.open').forEach(function(t){{t.classList.remove('open')}});if(o)return;var dd=el.querySelector('.dd');if(dd&&!dd.firstChild){{var p=el.closest('.dpanel'),stops=[];try{{stops=JSON.parse(p&&p.dataset.stops||'[]')}}catch(e){{}}var t0=el.dataset.t0===''?null:+el.dataset.t0,t1=el.dataset.t1===''?null:+el.dataset.t1,sh='';for(var si=0;si<stops.length;si++){{var st='';if(t0!==null&&t1!==null&&stops.length>=2){{st=_fmt12(t0+Math.round((t1-t0)*si/(stops.length-1)))}}sh+='<li><span class="dot"></span><span class="sn">'+_esc(stops[si])+'</span><span class="st">'+st+'</span></li>'}}dd.innerHTML='<span class="dd-in"><span class="dd-h">'+stops.length+' <span class="label-en">stoppages</span><span class="label-bn">স্টপেজ</span></span><ol>'+sh+'</ol><span class="dd-note"><span class="label-en">Stop times estimated from the trip departure + route length. Verify before travel.</span><span class="label-bn">স্টপের সময়গুলি আনুমানিক। ভ্রমণের আগে যাচাই করে নিন।</span></span></span>'}}el.classList.add('open');}}
(function(){{try{{var ist=new Date(Date.now()+19800000),nowM=ist.getUTCHours()*60+ist.getUTCMinutes();document.querySelectorAll('.dpanel').forEach(function(p){{var btns=p.querySelectorAll('.trip[data-t0]');for(var i=0;i<btns.length;i++){{var t=+btns[i].dataset.t0;if(!isNaN(t)&&t>=nowM){{btns[i].classList.add('is-next');var d=btns[i].querySelector('.v.dep');if(d)d.insertAdjacentHTML('beforeend','<span class="next-tag">Next</span>');break}}}}}})}}catch(e){{}}}})();</script>
<script defer src="../js/seo.bundle.js"></script>
</body></html>'''

def popular_html(others):
    if not others: return ''
    chips = ''.join(f'<a class="pchip" href="{esc(href)}"><span class="rn">{esc(rn)}</span>{esc(name)}</a>' for rn, name, href in others)
    return f'<section class="sec"><h2><span class="label-en">Popular Kolkata city bus routes</span><span class="label-bn">জনপ্রিয় কলকাতা শহরের বাস রুট</span></h2><div class="pchips">{chips}</div></section>'

def faq_html(faqs):
    items = ''.join(f'<details><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in faqs)
    return f'<section class="sec faq"><h2><span class="label-en">Frequently asked questions</span><span class="label-bn">সাধারণ প্রশ্ন উত্তর</span></h2>{items}</section>'

def about_html(txt):
    return f'<section class="sec"><h2><span class="label-en">About this route</span><span class="label-bn">এই রুটের বিবরণ</span></h2><div class="about">{txt}</div></section>'

def short_ends(t):
    """'DUDUM STATION -> HOWRAH STN.' -> ('Dum Dum Stn', 'Howrah Stn')"""
    p = (t or '').replace('->', '|').split('|')
    def fix(x):
        x = re.sub(r'\s+', ' ', x).strip(' .')
        x = re.sub(r'STATION|STN\.?|STN', 'Stn', x, flags=re.I)
        x = re.sub(r'\bDudum\b', 'Dum Dum', x, flags=re.I)
        x = re.sub(r'\bDunlof\b', 'Dunlop', x, flags=re.I)
        return x.title()
    return (fix(p[0]), fix(p[1])) if len(p) == 2 else (fix(t or ''), '')

# ---------------- city route with no published timetable (stops only) ----------------
def cstc_stops_page(route, obj, dirs, a0, b0, others):
    """City routes (AC-2, C43, S-9C …) have no published departure times — only
    the route and its stoppages. Renders the same CSTC design but stops-only."""
    title = f'{route} Bus Route: {a0} to {b0} | BusJatri'
    if len(title) > 68:
        title = f'{route} Bus Route — Kolkata City Bus | BusJatri'
    desc = (f'{route} Kolkata city bus route ({a0} to {b0}, {len(dirs[0].get("stoppages") or [])} stops): '
            f'frequency-based service, stop list & metro connections on BusJatri.')[:155]
    canonical = f'{BASE}/bus-time-table/cstc-{slug(route)}'

    btns, panels = [], []
    for di, d in enumerate(dirs):
        x, y = short_ends(d['direction'])
        stops = d.get('stoppages') or []
        btns.append(f'<button class="{"on" if di==0 else ""}" onclick="sw({di},this)">{esc(x)} <span class="ar">→</span> {esc(y)}</button>')
        lis = ''.join(f'<li><span class="cstc-stop-dot"></span>{esc(s)}</li>' for s in stops)
        panels.append(f'<div class="dpanel{" on" if di==0 else ""}" data-dir="{di}">'
                      f'<div class="meta">{len(stops)} <span class="label-en">stops · runs to frequency</span><span class="label-bn">স্টপ · ফ্রিকোয়েন্সি অনুযায়ী চলে</span></div>'
                      f'<section class="cstc-stops" style="margin-top:0"><div class="cstc-stops-head">'
                      f'<strong><span class="label-en">Stop list</span><span class="label-bn">স্টপ তালিকা</span></strong><span>{len(stops)} <span class="label-en">stops</span><span class="label-bn">স্টপ</span></span></div><ol>{lis}</ol></section></div>')
    stops0 = dirs[0].get('stoppages') or []
    body = (f'<div class="crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> / <a href="../kolkata-city-bus-timetable"><span class="label-en">Kolkata City Bus</span><span class="label-bn">কলকাতা শহরের বাস</span></a> / <span>{esc(route)}</span></div>'
            f'<section class="hero"><span class="eyebrow"><span class="label-en">WBTC city route</span><span class="label-bn">WBTC সিটি রুট</span></span>'
            f'<h1><span class="rcode">{esc(route)}</span>{esc(a0)} <span class="bi">⇄</span> {esc(b0)}</h1>'
            f'<div class="stats"><span class="stat"><b>{len(stops0)}</b> <span class="label-en">stops</span><span class="label-bn">স্টপ</span></span>'
            f'<span class="stat"><span class="label-en">Runs to <b>frequency</b></span><span class="label-bn"><b>ফ্রিকোয়েন্সি</b> অনুযায়ী চলে</span></span></div>'
            f'<p class="note" style="margin:10px 0 0;color:var(--ink-dim,#665);font-size:13.5px">'
            f'<span class="label-en">City buses on this route have no fixed departure times — they run to frequency. Times shown elsewhere are not published by the operator; confirm at the stand.</span>'
            f'<span class="label-bn">এই রুটে সিটি বাসগুলি নির্দিষ্ট সময়সূচি ছাড়া ফ্রিকোয়েন্সি অনুযায়ী চলে। স্ট্যান্ড থেকে সময় যাচাই করে নিন।</span></p></section>'
            f'<div class="dswitch" role="tablist">{"".join(btns)}</div>{"".join(panels)}')
    faqs = [(f'Does route {route} have a timetable?',
             f'No — {route} is a Kolkata city bus route and runs to frequency, so there are no fixed departure times. The route and its {len(stops0)} stoppages are listed here.'),
            (f'Which stops does route {route} cover?',
             f'Route {route} has {len(stops0)} stops: {", ".join(stops0[:8])}.'),
            (f'Where does route {route} run between?',
             f'Route {route} connects {a0} and {b0} in both directions.'),
            (f'Who runs route {route}?', f'Route {route} is a WBTC (West Bengal Transport Corporation) Kolkata city route.')]
    about = (f'<p>Route <b>{route}</b> is a Kolkata city bus route connecting <b>{esc(a0)}</b> and <b>{esc(b0)}</b> '
             f'in both directions, with {len(stops0)} stoppages. City buses run to frequency — there is no published timetable.</p>'
             f'<p>Spotted a change? <a href="../contact">Tell us</a>.</p>')
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    body += popular_html(others) + faq_html(faqs) + about_html(about)
    return shell(title, desc, canonical, body, jsonld)


# ---------------- CSTC page (with times) ----------------
def cstc_page(route, obj, others):
    dirs = obj.get('directions') or []
    a0, b0 = short_ends(dirs[0]['direction']) if dirs else ('', '')
    total = sum(len(d.get('departures') or []) for d in dirs)
    stops0 = (dirs[0].get('stoppages') or []) if dirs else []
    if total == 0:
        # city route with no published timetable — stops only
        return cstc_stops_page(route, obj, dirs, a0, b0, others)
    title = f'{route} Bus Timetable: {a0} to {b0} | BusJatri'
    if len(title) > 62:
        title = f'{route} Kolkata Bus Timetable ({a0} to {b0}) | BusJatri'
    if len(title) > 62:
        title = f'{route} Kolkata Bus Timetable | BusJatri'
    desc = (f'{route} WBTC/CSTC Kolkata bus timetable ({a0} to {b0}): {total} daily departures, '
            f'{len(stops0)} stops & terminal arrival timings on BusJatri.')[:155]
    canonical = f'{BASE}/bus-time-table/cstc-{slug(route)}'

    # direction switch
    btns = []
    panels = []
    for di, d in enumerate(dirs):
        x, y = short_ends(d['direction']); deps = d.get('departures') or []; arrs = d.get('arrivals') or []
        btns.append(f'<button class="{"on" if di==0 else ""}" onclick="sw({di},this)">{esc(x)} <span class="ar">→</span> {esc(y)}</button>')
        stops = d.get('stoppages') or []
        n = max(len(deps), len(arrs))
        rows = []
        for i in range(n):
            dp = f12(deps[i]) if i < len(deps) else '—'; ar = f12(arrs[i]) if i < len(arrs) else '—'
            rd = dur(deps[i], arrs[i]) if i < len(deps) and i < len(arrs) else ''
            t0 = mins(deps[i]) if i < len(deps) else None; t1 = mins(arrs[i]) if i < len(arrs) else None
            t0_attr = '' if t0 is None else str(t0); t1_attr = '' if t1 is None else str(t1)
            rows.append(f'<button class="trip" data-t0="{t0_attr}" data-t1="{t1_attr}" onclick="pick(this)"><span class="v dep">{esc(dp)}</span>'
                        f'<span class="mid"><span class="ride">{esc(rd) or "—"}</span><span class="chev">▾</span></span>'
                        f'<span class="v arr">{esc(ar)}</span>'
                        f'<span class="dd"></span></button>')
        stops_json = esc(json.dumps(stops, ensure_ascii=False, separators=(',', ':')))
        panels.append(f'<div class="dpanel{" on" if di==0 else ""}" data-dir="{di}" data-stops="{stops_json}">'
                      f'<div class="meta">{len(deps)} <span class="label-en">trips · first</span><span class="label-bn">ট্রিপ · প্রথম</span> {esc(f12(deps[0]) if deps else "—")} <span class="label-en">· last</span><span class="label-bn">· শেষ</span> {esc(f12(deps[-1]) if deps else "—")} · {len(stops)} <span class="label-en">stops</span><span class="label-bn">স্টপ</span></div>'
                      f'<div class="thead"><span><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></span><span class="m"><span class="label-en">ride · stops</span><span class="label-bn">সময় · স্টপ</span></span><span class="r"><span class="label-en">Arrival</span><span class="label-bn">পৌঁছানোর সময়</span></span></div>'
                      f'<div class="trips">{"".join(rows)}</div></div>')
    first_all = min((d.get('departures') or ['zz'])[0] for d in dirs if d.get('departures')) if any(d.get('departures') for d in dirs) else '—'
    last_all = max((d.get('departures') or ['00'])[-1] for d in dirs if d.get('departures')) if any(d.get('departures') for d in dirs) else '—'
    stops_html = ''
    if stops0:
        lis = ''.join(f'<li><span class="cstc-stop-dot"></span>{esc(s)}</li>' for s in stops0)
        stops_html = (f'<section class="cstc-stops" style="margin-top:0">'
                      f'<div class="cstc-stops-head"><strong><span class="label-en">Stop list</span><span class="label-bn">স্টপ তালিকা</span></strong><span>{len(stops0)} <span class="label-en">stops</span><span class="label-bn">স্টপ</span></span></div>'
                      f'<ol>{lis}</ol></section>')

    body = (f'<div class="crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> / <a href="../kolkata-city-bus-timetable"><span class="label-en">Kolkata City Bus</span><span class="label-bn">কলকাতা শহরের বাস</span></a> / <span>{esc(route)}</span></div>'
            f'<section class="hero"><span class="eyebrow"><span class="label-en">Official CSTC schedule</span><span class="label-bn">অফিসিয়াল CSTC সময়সূচি</span></span>'
            f'<h1><span class="rcode">{esc(route)}</span>{esc(a0)} <span class="bi">⇄</span> {esc(b0)}</h1>'
            f'<div class="stats"><span class="stat"><b>{total}</b> <span class="label-en">trips/day</span><span class="label-bn">ট্রিপ/দিন</span></span>'
            f'<span class="stat"><span class="label-en">First</span><span class="label-bn">প্রথম</span> <b>{esc(f12(first_all))}</b></span><span class="stat"><span class="label-en">Last</span><span class="label-bn">শেষ</span> <b>{esc(f12(last_all))}</b></span>'
            f'<span class="stat"><b>{len(stops0)}</b> <span class="label-en">stops</span><span class="label-bn">স্টপ</span></span></div></section>'
            f'<div class="dswitch" role="tablist">{"".join(btns)}</div>{"".join(panels)}'
            f'{stops_html}')
    faqs = [(f'What is the first {route} bus?', f'The first {route} bus departs at {f12(first_all)}.'),
            (f'What is the last {route} bus?', f'The last {route} bus departs at {f12(last_all)}.'),
            (f'How many stops does route {route} have?', f'Route {route} has {len(stops0)} stops: {", ".join(stops0[:8])}.'),
            (f'How many {route} trips run per day?', f'About {total} trips per day across both directions.'),
            (f'Is route {route} a CSTC Kolkata city bus?', f'Yes — {route} is an official CSTC city route ({a0} ⇄ {b0}).')]
    mid_stops = [s for s in stops0[1:-1] if s and s not in (a0, b0)]
    key_mid = ', '.join(mid_stops[::max(1, len(mid_stops)//5)][:5]) if mid_stops else ', '.join(stops0[:5])
    rc_u = route.upper()
    if rc_u.startswith('VS') or 'AIRPORT' in (a0 + ' ' + b0).upper():
        svc_note = f'Route <b>{esc(route)}</b> serves airport and express urban corridors with limited stops.'
        guide_href, guide_lbl = '../guides/howrah-santragachi-airport-bus-guide', 'Howrah & Airport Bus Guide'
    elif rc_u.startswith(('AC', 'E-')):
        svc_note = f'Route <b>{esc(route)}</b> operates air-conditioned WBTC/CSTC city coaches across key Kolkata offices and residential hubs.'
        guide_href, guide_lbl = '../guides/karunamoyee-salt-lake-bus-stand-guide', 'Salt Lake & Kolkata City Bus Guide'
    else:
        svc_note = f'Route <b>{esc(route)}</b> runs regular WBTC/CSTC city services linking <b>{esc(a0)}</b> and <b>{esc(b0)}</b>.'
        guide_href, guide_lbl = '../guides/esplanade-babughat-bus-stand-guide', 'Kolkata Terminus & City Bus Guide'
    about = (f'<p>{svc_note} Across both directions, <b>{total} scheduled trips/day</b> operate between <b>{esc(f12(first_all))}</b> and <b>{esc(f12(last_all))}</b> covering <b>{len(stops0)} stops</b>.</p>'
             + (f'<p><b>Major intermediate stops:</b> {esc(key_mid)}.</p>' if key_mid else '')
             + f'<p>Schedules reflect official West Bengal Transport Department / CSTC charts; traffic along central intersections may shift arrival times by 10–15 minutes. '
             f'Read our <a href="{guide_href}">{guide_lbl}</a> or <a href="../contact">report a timing update</a>.</p>')
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    body += popular_html(others) + faq_html(faqs) + about_html(about)
    return shell(title, desc, canonical, body, jsonld)

# ---------------- private city page (stops only) ----------------
def private_page(o, d, buses, others, robots=None, canon_slug=None, has_cstc=False):
    rn = routenum(buses[0].get('bus_name'))
    stops = collect_stops(buses)
    operators = sorted({(b.get('operator') or '').strip() for b in buses if (b.get('operator') or '').strip()})
    op = ' · '.join(operators[:2]) or 'Kolkata city bus'
    n = len(stops)
    if rn and rn != 'City Bus':
        title = f'{o} to {d} Bus Route ({rn}) | BusJatri'
        if len(title) > 64:
            title = f'{o} to {d} Bus ({rn}) | BusJatri'
    else:
        title = f'{o} to {d} Bus Route & Stops | BusJatri'
    if len(title) > 64:
        title = f'{o} to {d} Bus Route | BusJatri'
    _rn_desc = f' {rn}' if (rn and rn != 'City Bus') else ''
    desc = (f'{o} to {d}{_rn_desc} Kolkata city bus route — full {n} stoppages and daytime frequency info in English and Bengali on BusJatri.')[:300]
    canonical = f'{BASE}/bus-time-table/{canon_slug or (slug(o) + "-to-" + slug(d))}'
    items = []
    for i, s in enumerate(stops):
        cls_end = ' class="end"' if i in (0, n - 1) else ''
        bn_str = f"<span class='bn'>{esc(bn(s))}</span>" if bn(s) else ""
        items.append(f'<li{cls_end}><span class="dot"></span><span class="sn">{esc(s)}</span>{bn_str}</li>')
    li = ''.join(items)
    h1_tag = (
        f'<h1><span class="rcode">{esc(rn)}</span>{esc(o)} <span class="bi">→</span> {esc(d)} Stops</h1>'
        if has_cstc else
        f'<h1><span class="rcode">{esc(rn)}</span>{esc(o)} <span class="bi">⇄</span> {esc(d)}</h1>'
    )
    body = (f'<div class="crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> / <a href="../kolkata-city-bus-timetable"><span class="label-en">Kolkata City Bus</span><span class="label-bn">কলকাতা শহরের বাস</span></a> / <span>{esc(rn)}</span></div>'
            f'<section class="hero"><span class="eyebrow"><span class="label-en">Kolkata city bus</span><span class="label-bn">কলকাতা শহরের বাস</span></span>'
            f'{h1_tag}'
            f'<div class="stats"><span class="stat"><b>{n}</b> <span class="label-en">stops</span><span class="label-bn">স্টপ</span></span><span class="stat">{esc(op)}</span>'
            f'<span class="stat"><span class="label-en">Runs to <b>frequency</b></span><span class="label-bn"><b>ফ্রিকোয়েন্সি</b> অনুযায়ী চলে</span></span></div></section>'
            f'<div class="meta">{n} <span class="label-en">route stops ·</span><span class="label-bn">রুট স্টপ ·</span> {esc(o)} ⇄ {esc(d)}</div>'
            f'<ol class="stoplist">{li}</ol>'
            f'<div class="notime-note"><span class="label-en">Regular daytime interval service — Kolkata intra-city buses run to frequency without fixed stand departure charts. The full stop-by-stop route is listed above; confirm intervals at the stand. Know specific trip times? <a href="../contact">Share them</a>.</span>'
            f'<span class="label-bn">কলকাতার সিটি বাস সাধারণত নির্দিষ্ট বিরতিতে (ফ্রিকোয়েন্সি অনুযায়ী) চলাচল করে। সম্পূর্ণ স্টপেজ তালিকা উপরে দেওয়া হলো; নির্দিষ্ট সময় জানা থাকলে <a href="../contact">আমাদের জানান</a>।</span></div>')
    faqs = [(f'Which stops does the {rn} bus cover?', f'It runs {o} ⇄ {d} via {n} stops: {", ".join(stops[:8])}.'),
            (f'What are the {o} to {d} bus timings?', f'Route {rn} runs as a daytime frequency service between {o} and {d} across {n} stops; confirm exact departure frequency at the local bus stand.'),
            (f'Is {rn} a Kolkata city bus?', f'Yes — {rn} is a Kolkata city bus route ({o} ⇄ {d}).'),
            (f'How many stops are on this route?', f'{n} stops are listed on this route.')]
    mid_stops = [s for s in stops[1:-1] if s and s.lower() not in (o.lower(), d.lower())]
    key_mid = ', '.join(mid_stops[::max(1, len(mid_stops)//5)][:6]) if mid_stops else ', '.join(stops[:6])
    bt_all = ' '.join((b.get('bus_type') or '') for b in buses).lower()
    if 'ac' in bt_all and 'non' not in bt_all:
        cat_txt = 'an air-conditioned (AC) Kolkata city corridor'
    elif 'mini' in bt_all:
        cat_txt = 'a Kolkata Mini Bus city corridor'
    else:
        cat_txt = 'a daily stage-carriage Kolkata city bus corridor'
    about = (f'<p>Route <b>{esc(rn)}</b> ({esc(op)}) operates as {cat_txt} linking <b>{esc(o)}</b> and <b>{esc(d)}</b> across <b>{n} listed stoppages</b>.</p>'
             + (f'<p><b>Key halts along the alignment:</b> {esc(key_mid)}.</p>' if key_mid else '')
             + f'<p>Unlike long-distance reservation coaches, intra-city buses on <b>{esc(o)} ⇄ {esc(d)}</b> run to daytime interval frequency rather than fixed counter departure charts. Confirm fare and return timings at your boarding stop or explore our <a href="../guides/sbstc-nbstc-wbtc-bus-booking-guide">Kolkata &amp; WB Bus Guide</a>.</p>')
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    body += popular_html(others) + faq_html(faqs) + about_html(about)
    return shell(title, desc, canonical, body, jsonld, robots=robots)

def main():
    os.makedirs(OUT, exist_ok=True)
    # CSTC routes
    cstc = json.load(open(CSTC, encoding='utf-8')) if os.path.exists(CSTC) else {}
    cstc = cstc.get('routes', cstc)
    cstc_list = []
    for route, obj in cstc.items():
        ds = obj.get('directions') or []
        if not ds: continue
        a, b = short_ends(ds[0]['direction'])
        cstc_list.append((route, a, b, f'cstc-{slug(route)}'))
    # write CSTC pages
    n_cstc = 0
    for route, obj in cstc.items():
        ds = obj.get('directions') or []
        if not ds: continue
        others = [(r, f'{a} ⇄ {b}', f'cstc-{slug(r)}') for r, a, b, h in cstc_list if r != route][:8]
        page = cstc_page(route, obj, others)
        open(os.path.join(OUT, f'cstc-{slug(route)}.html'), 'w', encoding='utf-8').write(page)
        n_cstc += 1
    # private city routes
    data = json.load(open(DATA, encoding='utf-8'))
    buses = data['buses'] if isinstance(data, dict) else data
    groups = {}
    for b in buses:
        o, d = (b.get('origin') or '').strip(), (b.get('destination') or '').strip()
        if o and d and is_city(o) and is_city(d):
            groups.setdefault((norm_place(o), norm_place(d)), []).append(b)
    by_rn = {}
    for b in buses:
        rn = routenum(b.get('bus_name'))
        if rn and b.get('stoppages'): by_rn.setdefault(rn, []).append(b)
    # popular private chips (first 8)
    priv_keys = sorted(groups.keys())
    n_priv = 0
    for (o, d), bs in groups.items():
        if not collect_stops(bs):
            bs = bs + by_rn.get(routenum(bs[0].get('bus_name')), [])
        others = [(routenum(groups[k][0].get('bus_name')), f'{k[0]} ⇄ {k[1]}', f'{slug(k[0])}-to-{slug(k[1])}')
                  for k in priv_keys if k != (o, d)][:8]
        # Untimed city mirror pairs (A->B and B->A for the exact same route):
        # keep primary direction indexed, mark reverse mirror noindex + canonical -> primary.
        cur_s = f'{slug(o)}-to-{slug(d)}'
        rev_s = f'{slug(d)}-to-{slug(o)}'
        has_rev = (d, o) in groups
        has_time = any((b.get('departure_time') or '').strip() for b in bs)
        is_mirror = (has_rev and not has_time and rev_s < cur_s) or (not has_time and len(collect_stops(bs)) < 3)
        page = private_page(
            o, d, bs, others,
            robots='noindex, follow' if is_mirror else None,
            canon_slug=rev_s if is_mirror else cur_s,
            has_cstc=routenum(bs[0].get('bus_name')) in cstc,
        )
        open(os.path.join(OUT, f'{cur_s}.html'), 'w', encoding='utf-8').write(page)
        n_priv += 1
    # Ensure all route sitemaps exclude any noindex city/route pages
    for sm_name in ('sitemap.xml', 'sitemap-city.xml', 'sitemap-popular.xml'):
        sm_path = os.path.join(ROOT, sm_name)
        if os.path.exists(sm_path):
            sm_txt = open(sm_path, encoding='utf-8').read()
            def keep_loc(m):
                url = m.group(1)
                fn = url.rstrip('/').split('/')[-1] + '.html'
                fp = os.path.join(OUT, fn)
                if os.path.exists(fp) and 'content="noindex' in open(fp, encoding='utf-8', errors='ignore').read(2500).lower():
                    return ''
                return m.group(0)
            sm_new = re.sub(r'<url><loc>([^<]+)</loc>.*?</url>\n?', keep_loc, sm_txt)
            open(sm_path, 'w', encoding='utf-8').write(sm_new)
    print(f'CSTC pages: {n_cstc} | private city pages: {n_priv}')

if __name__ == '__main__':
    main()
