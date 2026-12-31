#!/usr/bin/env python3
"""Add a data-driven, visible FAQ + richer FAQ JSON-LD to every route page.

For each bus-time-table/<from>-to-<to>.html page, computes real answers from
data/busjatri_data.json: first bus, last bus, night buses, journey duration,
operators, via-stoppages and (for SBSTC routes) fare. The generator's own
plain FAQ section is removed (superseded); the FAQPage JSON-LD is replaced;
the visible FAQ section is re-created idempotently. Times may be AM/PM or
24-hour (09:00) format. The answer class is `bjfa` (NOT `faq-a` — that
class is used by seo.css with max-height:0 and would hide the answers).
Run with no arguments.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'bus-time-table'
DATA = json.loads((ROOT / 'data' / 'busjatri_data.json').read_text(encoding='utf-8'))

TIME_RE = re.compile(r'^(?:PRE\s+)?(\d{1,2})[:.](\d{2})(?:\s*(AM|PM))?$', re.I)

def to_min(t):
    m = TIME_RE.match((t or '').strip())
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    ap = (m.group(3) or '').upper()
    if ap == 'AM':
        h = 0 if h == 12 else h
    elif ap == 'PM':
        h = 12 if h == 12 else h + 12
    # no AM/PM -> 24-hour clock (09:00 -> 9:00 AM, 17:00 -> 5:00 PM)
    if h > 23:
        return None
    v = h * 60 + mi
    return None if v == 0 else v  # 0:00 is junk data, treat as missing

def fmt(m):
    h, mi = divmod(m, 60)
    ap = 'AM' if h < 12 else 'PM'
    h12 = h % 12 or 12
    return f'{h12}:{mi:02d} {ap}'

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', (s or '').lower()).strip('-')

AMP = chr(38)
def esc(s):
    return (s or '').replace(AMP, AMP + 'amp;').replace('<', AMP + 'lt;').replace('>', AMP + 'gt;').replace('"', AMP + 'quot;')

# ---- route -> buses index (from ROUTES plus a reverse scan for full coverage) ----
ROUTES = DATA.get('routes') or {}
BUSES_BY_ID = {b['id']: b for b in DATA['buses']}

slug_buses = {}
for slug_key, r in ROUTES.items():
    r_list = [BUSES_BY_ID[i] for i in (r.get('bus_ids') or []) if i in BUSES_BY_ID]
    slug_buses[slug_key] = r_list
    if r.get('from') and r.get('to'):
        to_key = slug(f"{r['from']}-to-{r['to']}")
        if to_key:
            slug_buses.setdefault(to_key, [])
            for b in r_list:
                if b not in slug_buses[to_key]:
                    slug_buses[to_key].append(b)
for b in DATA['buses']:
    s = slug(f"{b.get('origin','')}-to-{b.get('destination','')}")
    if s:
        slug_buses.setdefault(s, [])
        if b not in slug_buses[s]:
            slug_buses[s].append(b)

# ---- SBSTC fare map ----
FARE = {}
sb = ROOT / 'data' / 'sbstc_routes.json'
if sb.exists():
    try:
        for r in json.loads(sb.read_text(encoding='utf-8')):
            if r.get('fare'):
                FARE[slug(r.get('name', ''))] = r['fare']
    except Exception as e:
        print('  sbstc fares skipped:', e)

FAQ_CSS = '<style>.bj-faq{margin:26px 0 6px}.bj-faq h2{font-size:1.12rem;margin:0 0 10px}.bj-faq details{border:1px solid var(--line,rgba(33,28,22,.13));border-radius:10px;margin:8px 0;background:var(--surface,#fffdf7)}.bj-faq summary{padding:10px 14px;cursor:pointer;font-weight:600;font-size:.92rem;list-style:none;color:var(--ink,#211c16)}.bj-faq summary::-webkit-details-marker{display:none}.bj-faq summary::after{content:"+";float:right;color:var(--amber,#b8791f);font-weight:700}.bj-faq details[open] summary::after{content:"\\2013"}.bj-faq .bjfa{padding:0 14px 12px;color:var(--ink-dim,#6f6653);font-size:.88rem;line-height:1.55}</style>'

JSONLD_RE = re.compile(r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@type": "FAQPage".*?</script>', re.S)
ANY_JSONLD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
FAQ_SECTION_RE = re.compile(r'<section class="bj-faq".*?</section>\s*', re.S)
DIV_FAQ_RE = re.compile(r'<div class="bj-faq">.*?</div>\s*', re.S)
FAQ_STYLE_RE = re.compile(r'<style>\.bj-faq\{.*?</style>\s*', re.S)
# the generator's own (smaller, plain) FAQ section — superseded by bj-faq
OLD_FAQ_RE = re.compile(r'<section class="seo-section">\s*<h[23] class="section-title">FAQ</h[23]>.*?</section>', re.S)

def _replace_faq_jsonld(html_text, new_tag):
    """Ensure exactly one FAQPage JSON-LD exists without dropping BreadcrumbList."""
    replaced = [False]
    def _sub(m):
        raw = m.group(1).strip()
        if '"FAQPage"' not in raw:
            return m.group(0)
        try:
            obj = json.loads(raw)
        except Exception:
            if not replaced[0]:
                replaced[0] = True
                return new_tag
            return ''
        if isinstance(obj, list):
            kept = [x for x in obj if not (isinstance(x, dict) and x.get('@type') == 'FAQPage')]
            parts = []
            if kept:
                out_json = kept[0] if len(kept) == 1 else kept
                parts.append('<script type="application/ld+json">' + json.dumps(out_json, ensure_ascii=False) + '</script>')
            if not replaced[0]:
                replaced[0] = True
                parts.append(new_tag)
            return '\n'.join(parts)
        if isinstance(obj, dict) and obj.get('@type') == 'FAQPage':
            if not replaced[0]:
                replaced[0] = True
                return new_tag
            return ''
        return m.group(0)

    out = ANY_JSONLD_RE.sub(_sub, html_text)
    if not replaced[0] and '</head>' in out:
        out = out.replace('</head>', new_tag + '\n</head>', 1)
    return out

def first_dep(b):
    t = to_min(b.get('departure_time'))
    if t is not None:
        return t
    for s in (b.get('stoppages') or []):
        t = to_min(s.get('up_time'))
        if t is not None:
            return t
    return None

def _crosses_midnight(b):
    """True if the listed stop times go backwards at any point, i.e. the
    service runs past midnight (Ranibandh 4:15 PM ... Raiganj 4:00 AM ...)."""
    prev = None
    for s in b.get('stoppages') or []:
        t = to_min(s.get('up_time'))
        if t is None:
            continue
        if prev is not None and t < prev:
            return True
        prev = t
    return False


def journey_mins(b):
    d, a = to_min(b.get('departure_time')), to_min(b.get('arrival_time'))
    if d is None or a is None:
        return None
    if a < d:
        # An arrival earlier than the departure is one of two things:
        #  * a genuine overnight service -> arrival is the NEXT day (+24h)
        #  * the old "PM arrival recorded as AM" data bug -> +12h
        # The stoppage sequence tells them apart: if the listed stop times go
        # backwards, the bus really does cross midnight.
        a += 1440 if _crosses_midnight(b) else 720
        if a < d:
            a += 720
    return a - d

def build_qa(fr, to, buses, est_fare=None, from_dom=False):
    fr_t, to_t = (fr or '').strip(), (to or '').strip()
    frL, toL = fr_t.lower(), to_t.lower()
    fwd = [b for b in buses if (b.get('origin') or '').lower() == frL and (b.get('destination') or '').lower() == toL]
    pool = buses if from_dom else (fwd or buses)
    deps = [d for d in (first_dep(b) for b in pool) if d is not None]
    qa = []
    if deps:
        qa.append((f"What is the first bus from {fr_t} to {to_t}?",
                   f"The first bus from {fr_t} to {to_t} departs at {fmt(min(deps))}."))
        qa.append((f"What is the last bus from {fr_t} to {to_t}?",
                   f"The last bus from {fr_t} to {to_t} departs at {fmt(max(deps))}."))
        qa.append((f"How many buses run from {fr_t} to {to_t}?",
                   f"{len(pool)} bus services are listed on this route" +
                   (" (including return services)." if not fwd else ".")))
        night = sorted(d for d in deps if d >= 20 * 60 or d < 5 * 60)
        if night:
            qa.append((f"Is there any night bus from {fr_t} to {to_t}?",
                       "Late-night and early-morning buses depart at " +
                       ", ".join(fmt(d) for d in night[:5]) + "."))
        else:
            qa.append((f"Is there any night bus from {fr_t} to {to_t}?",
                       f"No night service is listed on this route. The last bus leaves at {fmt(max(deps))} and services resume in the morning."))
    else:
        _city = any(("kolkata-travel-router" in (b.get("source") or "").lower()
                     or "kolbusopedia" in (b.get("source") or "").lower()
                     or "wbbustime" in (b.get("source") or "").lower()) for b in pool)
        if _city:
            qa.append((f"What is the bus timing from {fr_t} to {to_t}?",
                       f"{fr_t} to {to_t} is a Kolkata city or suburban route where buses run by frequency rather than fixed departure times. Check the route and stoppages above, and confirm at the stop."))
        else:
            qa.append((f"What is the bus timing from {fr_t} to {to_t}?",
                       "Timings for this route are still being collected. Please check the timetable above for any listed services, or ask at the bus stand."))
        qa.append((f"How many buses run from {fr_t} to {to_t}?",
                   f"{len(pool)} bus services are listed on this route."))
    durs = [d for d in (journey_mins(b) for b in pool) if d and 0 < d <= 18 * 60]
    if durs:
        avg = sum(durs) // len(durs)
        qa.append((f"How long does the bus take from {fr_t} to {to_t}?",
                   f"The journey takes roughly {avg // 60} hour{'s' if avg // 60 != 1 else ''} {avg % 60} minute{'s' if avg % 60 != 1 else ''}, depending on traffic and stoppages."))
    ops = sorted({
        ('Government' if (b.get('is_government') or any(k in ((b.get('bus_type') or '') + ' ' + (b.get('operator') or '') + ' ' + (b.get('bus_name') or '')).lower()
                                                        for k in ('gov', 'sbstc', 'nbstc', 'wbtc', 'cstc')))
         else 'Private')
        for b in pool
    })
    if ops:
        op_names = []
        op_seen = set()
        for b in pool:
            raw_op = (b.get('operator') or '').strip()
            raw_bn = (b.get('bus_name') or '').strip()
            up_all = f"{raw_op} {raw_bn}".upper()
            cand = None
            for corp in ('SBSTC', 'NBSTC', 'WBTC', 'CSTC'):
                if corp in up_all:
                    cand = corp
                    break
            if not cand:
                if raw_op and raw_op.lower() not in ('private', 'government', '-', '—', 'n/a'):
                    cand = raw_op
                elif raw_bn and len(raw_bn) < 26 and raw_bn.lower() not in ('bus service', 'private', 'government'):
                    cand = raw_bn
            if cand:
                k = cand.lower()
                if k not in op_seen:
                    op_seen.add(k)
                    op_names.append(cand)
        sample = ", ".join(op_names[:4])
        qa.append((f"Which operators run buses on the {fr_t} to {to_t} route?",
                   f"Services include {' and '.join(ops).lower()} operators" + (f" such as {sample}." if sample else ".")))
    # via stoppages from the bus with the most stops
    best = max(pool, key=lambda b: len(b.get('stoppages') or []), default=None)
    if best and best.get('stoppages'):
        via = [
            s.get('name') for s in best['stoppages']
            if s.get('name') and s.get('name').strip().lower() not in (frL, toL)
        ][:8]
        if len(via) >= 2:
            qa.append((f"Which places does the {fr_t} to {to_t} bus pass through (via)?",
                       "The main stoppages on the way are " + ", ".join(via) + "."))
    # corridor / route-variant note (e.g. Siliguri-Cooch Behar runs two corridors)
    note = next((b.get('via_note') for b in pool if b.get('via_note')), None)
    if note:
        qa.append((f"Does the {fr_t} to {to_t} bus run via more than one route?", note))
    # operator service note (e.g. "only service on this corridor", "last bus of the day")
    svc = next((b.get('service_note') for b in pool if b.get('service_note')), None)
    if svc:
        qa.append((f"Any important notes about the {fr_t} to {to_t} bus service?", svc))
    fare = FARE.get(slug(f"{fr_t}-to-{to_t}"))
    if fare:
        qa.append((f"What is the bus fare from {fr_t} to {to_t}?",
                   f"The listed SBSTC fare for this route is {fare}. Private bus fares may differ; confirm with the conductor."))
    else:
        bus_fare = next(((b.get('fare') or '').strip() for b in pool
                         if (b.get('fare') or '').strip()), None)
        if bus_fare:
            qa.append((f"What is the bus fare from {fr_t} to {to_t}?",
                       f"The listed fare for this route is {bus_fare}. Fares vary by bus type and are approximate; confirm with the conductor."))
        elif est_fare:
            qa.append((f"What is the bus fare from {fr_t} to {to_t}?",
                       f"Estimated bus fare for this route is around {est_fare} depending on bus type (non-AC/AC). Confirm exact fare with the conductor."))
        else:
            qa.append((f"What is the bus fare from {fr_t} to {to_t}?",
                       "Fares for this route are not listed yet. West Bengal bus fares depend on distance and bus type. Confirm the exact fare with the conductor or at the bus stand counter."))
    return qa

def render(qa, fr_t, to_t):
    items = "".join(
        f'<details class="faq-item"><summary>{esc(q)}</summary><div class="bjfa">{esc(a)}</div></details>'
        for q, a in qa)
    sec = (f'{FAQ_CSS}\n<section class="bj-faq" aria-label="FAQ">'
           f'<h2>Frequently Asked Questions: {esc(fr_t)} to {esc(to_t)}</h2>{items}</section>')
    mainentity = json.dumps([
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa],
        ensure_ascii=False)
    jsonld = ('<script type="application/ld+json">{"@context": "https://schema.org", '
              '"@type": "FAQPage", "mainEntity": ' + mainentity + '}</script>')
    return sec, jsonld

def _clean_tags(txt):
    return re.sub(r'<[^>]+>', '', txt or '').strip()

def _slice_segment(b, fr_t, to_t):
    """Trim pass-through bus metadata to the requested origin->destination segment."""
    orig = (b.get('origin') or '').strip()
    dest = (b.get('destination') or '').strip()
    if orig.lower() == fr_t.lower() and dest.lower() == to_t.lower():
        return b
    seq = []
    if orig:
        seq.append({'name': orig, 't': b.get('departure_time') or ''})
    for s in (b.get('stoppages') or []):
        nm = (s.get('name') or '').strip()
        if nm:
            seq.append({'name': nm, 't': s.get('up_time') or ''})
    if dest:
        seq.append({'name': dest, 't': b.get('arrival_time') or ''})
    names_l = [x['name'].lower() for x in seq]
    fr_l, to_l = fr_t.lower(), to_t.lower()
    io = next((i for i, x in enumerate(names_l) if x == fr_l), None)
    it = next((i for i, x in enumerate(names_l) if io is not None and i > io and x == to_l), None)
    if io is None or it is None:
        return b
    seg = seq[io:it + 1]
    out = dict(b)
    out['origin'] = fr_t
    out['destination'] = to_t
    if seg[0]['t'] and to_min(seg[0]['t']):
        out['departure_time'] = seg[0]['t']
    if seg[-1]['t'] and to_min(seg[-1]['t']):
        out['arrival_time'] = seg[-1]['t']
    else:
        out['arrival_time'] = ''
    out['stoppages'] = [{'name': x['name'], 'up_time': x['t']} for x in seg[1:-1]]
    out['fare'] = ''
    out['via_note'] = ''
    out['service_note'] = ''
    return out


def _extract_dom_buses(s, fr_t, to_t):
    """Extract all buses rendered on the page (handles via-stop/passing-through and reverse pages)."""
    out = []
    seen = set()
    for row_m in re.finditer(r'class="bus-row"[^>]*>(.*?)</a>\s*</div>', s, re.S):
        blk = row_m.group(0)
        bm = re.search(r'#/bus/([^"#?\']+)', blk)
        if not bm:
            continue
        bid = bm.group(1)
        if bid not in BUSES_BY_ID or bid in seen:
            continue
        seen.add(bid)
        b = _slice_segment(dict(BUSES_BY_ID[bid]), fr_t, to_t)
        dm = re.search(r'class="dep-t"[^>]*>\s*(?:<span class="label-en">)?([^<]+)', blk)
        if dm and to_min(dm.group(1)):
            b['departure_time'] = dm.group(1).strip()
        out.append(b)
    if not out:
        for bid in re.findall(r'(?:href|location\.href)\s*=\s*["\'](?:\.\./|/)?(?:index\.html)?#/bus/([^"#?\']+)["\']', s):
            if bid in BUSES_BY_ID and bid not in seen:
                seen.add(bid)
                out.append(_slice_segment(dict(BUSES_BY_ID[bid]), fr_t, to_t))
    if out:
        return out
    for m in re.finditer(r'class="bus-row"[^>]*>.*?<div class="dep"[^>]*>(.*?)</div>.*?<div class="op"[^>]*>(.*?)</div>', s, re.S):
        dep_block, op_txt = m.group(1), _clean_tags(m.group(2))
        dep_t = _clean_tags(dep_block.split('<small')[0])
        out.append({
            'id': '',
            'bus_name': op_txt.split('·')[0].strip(),
            'bus_type': 'Government' if 'badge-gov' in m.group(0) else ('AC' if 'badge-ac' in m.group(0) else 'Private'),
            'origin': fr_t,
            'destination': to_t,
            'departure_time': dep_t,
            'arrival_time': '',
            'stoppages': [],
            'fare': '',
        })
    return out

def main():
    n_ok = n_skip = n_via = 0
    for p in sorted(PAGES.glob('*.html')):
        if p.name == 'index.html':
            continue
        s = p.read_text(encoding='utf-8')
        if 'cstc-city.css' in s:
            # Kolkata city route pages are managed by build_city_route_pages.py and have their own dedicated FAQ.
            if '<section class="bj-faq"' in s or '<div class="bj-faq"' in s:
                s = FAQ_SECTION_RE.sub('', s)
                s = DIV_FAQ_RE.sub('', s)
                s = FAQ_STYLE_RE.sub('', s)
                p.write_text(s, encoding='utf-8')
            n_skip += 1
            continue
        key = p.stem
        if key.startswith('buses-from-') or key.endswith('-buses'):
            n_skip += 1
            continue
        # route-via-stoppages pages (*-via-*.html) without a Bus Route Guide carry their own custom FAQ <details>
        if '-via-' in key and 'Bus Route Guide' not in s:
            s2 = FAQ_SECTION_RE.sub('', s)
            s2 = DIV_FAQ_RE.sub('', s2)
            s2 = FAQ_STYLE_RE.sub('', s2)
            qa_pairs = []
            for dm in re.finditer(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>\s*</details>', s2, re.S):
                q_t = _clean_tags(dm.group(1))
                a_t = _clean_tags(dm.group(2))
                if q_t and a_t:
                    qa_pairs.append((q_t, a_t))
            if qa_pairs:
                me = json.dumps([
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in qa_pairs
                ], ensure_ascii=False)
                jld = ('<script type="application/ld+json">{"@context": "https://schema.org", '
                       '"@type": "FAQPage", "mainEntity": ' + me + '}</script>')
                s2 = _replace_faq_jsonld(s2, jld)
            if s2 != s:
                p.write_text(s2, encoding='utf-8')
            n_via += 1
            continue
        # route names: try ROUTES first, else from the h1 (including bilingual .label-en)
        r = ROUTES.get(key) or {}
        fr, to = r.get('from'), r.get('to')
        if not fr:
            m = re.search(r'<h1>(?:<span class="label-en">)?([^<]+?)\s*<span[^>]*class="arr"[^>]*>.*?</span>\s*([^<]+?)(?:</span>|</h1>)', s)
            if m:
                fr, to = m.group(1).strip(), m.group(2).strip()
        if not fr:
            m2 = re.match(r'(.+?)-to-(.+)$', key)
            if m2:
                fr = m2.group(1).replace('-', ' ').title()
                to = m2.group(2).replace('-', ' ').title()
        if not fr or not to:
            n_skip += 1
            continue
        dom_buses = _extract_dom_buses(s, fr, to)
        db_buses = slug_buses.get(key) or []
        from_dom = len(dom_buses) >= len(db_buses) and len(dom_buses) > 0
        buses = dom_buses if from_dom else db_buses
        fm = re.search(r'(?:Est\.\s*Bus Fare.*?<div class="bj-sum-v">\s*(?:<span class="label-en">)?|💰\s*(?:<span class="label-en">)?)(₹[^<]+)', s, re.S)
        est_fare = fm.group(1).strip() if fm else None
        qa = build_qa(fr, to, buses, est_fare=est_fare, from_dom=from_dom)
        sec, jsonld = render(qa, fr, to)
        s = FAQ_SECTION_RE.sub('', s)
        s = DIV_FAQ_RE.sub('', s)
        s = FAQ_STYLE_RE.sub('', s)
        s = OLD_FAQ_RE.sub('', s)
        s = _replace_faq_jsonld(s, jsonld)
        if '</main>' in s:
            s = s.replace('</main>', sec + '\n</main>', 1)
        elif '</body>' in s:
            s = s.replace('</body>', sec + '\n</body>', 1)
        else:
            n_skip += 1
            continue
        p.write_text(s, encoding='utf-8')
        n_ok += 1
    print(f'FAQ added to {n_ok} route pages, {n_via} via-route pages cleaned ({n_skip} skipped)')

if __name__ == '__main__':
    main()
