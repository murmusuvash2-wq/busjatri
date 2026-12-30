#!/usr/bin/env python3
"""Scrape missing return (down_time) timings into data-raw/return_times_scraped.json.

Sources:
1. Existing local caches in data-raw/ (wbbus_in_scraped, wbbus_full_scraped, bussathi_new_batch, rural_fast_20261206)
2. Live wbbus.in pages matching missing-down DB buses (by URL, reg_no, or slug O/D+name)
3. Live bussathi.in pages from sitemap.xml (fixed JSON-LD \& handling + direct <table> parser)
4. Live busgo.in pages (direct detail_urls + reg_no sitemap matches; real data-tl-dir="down" stops only)

Resumable via data-raw/return_times_cache.json (per-URL cache).
"""
import concurrent.futures
import glob
import html as H
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "busjatri_data.json"
CACHE_FILE = ROOT / "data-raw" / "return_times_cache.json"
OUT_FILE = ROOT / "data-raw" / "return_times_scraped.json"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

STOP_NOISE_RE = re.compile(r"(?:\bPRE\b|\d{1,2}:\d{2}\s*(?:AM|PM)|\b(?:AM|PM)\b\s+\d)", re.I)


def clean(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def norm_reg(r):
    return re.sub(r"[^A-Z0-9]", "", str(r or "").upper())


def norm_p(p):
    s = str(p or "").lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"\b(?:bus stand|stand|more|more\.|station|rly|railway|terminus|depot|bazar|bazaar|hat)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def norm_time(t):
    s = clean(t).upper().replace("NOON", "PM").replace(".", ":")
    m = re.search(r"(\d{1,2}):(\d{2})\s*(AM|PM)?", s, re.I)
    if not m:
        return ""
    h, mn = int(m.group(1)), int(m.group(2))
    mer = (m.group(3) or "").upper()
    if mn >= 60 or h > 23:
        return ""
    if not mer:
        mer = "AM" if h < 12 else "PM"
        h = 12 if h == 0 else (h - 12 if h > 12 else h)
    else:
        if h == 0:
            h = 12
        elif h > 12:
            h = h - 12
    return f"{h}:{mn:02d} {mer}"


def fetch(url, delay=0.12, retries=3):
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(retries):
        try:
            if delay:
                time.sleep(delay)
            with urllib.request.urlopen(req, timeout=14, context=ctx) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                time.sleep(2.0 * (attempt + 1))
                continue
            if attempt == retries - 1:
                return None
            time.sleep(0.7)
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(0.7)
    return None


def parse_wbbus(html_text, url):
    if not html_text:
        return None
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import scrape_wbbus_all as sw
    rec = sw.parse_bus_page(html_text, url)
    if not rec:
        return None
    stops = []
    for s in (rec.get("stoppages") or []):
        nm = clean(s.get("name"))
        if not nm or STOP_NOISE_RE.search(nm):
            continue
        dt = norm_time(s.get("down_time"))
        ut = norm_time(s.get("up_time"))
        stops.append({"name": nm, "up_time": ut, "down_time": dt})
    dn_cnt = sum(1 for s in stops if s["down_time"])
    if dn_cnt == 0:
        return None
    return {
        "source": "wbbus.in",
        "url": url,
        "bus_name": clean(rec.get("bus_name")),
        "reg_no": norm_reg(rec.get("reg_no")),
        "origin": clean(rec.get("origin")),
        "destination": clean(rec.get("destination")),
        "departure_time": norm_time(rec.get("departure_time")),
        "down_count": dn_cnt,
        "stoppages": stops,
    }


def parse_bussathi(html_text, url):
    if not html_text:
        return None
    bus_name = ""
    reg_no = ""
    origin = ""
    dest = ""
    dep = ""

    # 1. Try JSON-LD (sanitize invalid backslash escapes like \&)
    for raw_js in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html_text, re.S | re.I):
        fixed = re.sub(r'\\([^"\\/bfnrtu])', r'\1', raw_js)
        try:
            d = json.loads(fixed)
            if isinstance(d, dict) and d.get("@type") == "BusTrip":
                bus_name = clean(H.unescape(d.get("name", "")))
                reg_no = norm_reg(d.get("identifier", ""))
                origin = clean(H.unescape((d.get("departureBusStop") or {}).get("name", "")))
                dest = clean(H.unescape((d.get("arrivalBusStop") or {}).get("name", "")))
                dep = norm_time(d.get("departureTime", ""))
                break
        except Exception:
            pass

    # 2. Fallbacks from title/h1/irow
    if not bus_name:
        mh1 = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, re.S | re.I)
        if mh1:
            bus_name = clean(H.unescape(re.sub(r"<[^>]+>", " ", mh1.group(1))))
    if not reg_no:
        mt = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
        if mt:
            mreg = re.search(r"\(([A-Z]{2}\s*[0-9A-Z]{4,10})\)", H.unescape(mt.group(1)), re.I)
            if mreg:
                reg_no = norm_reg(mreg.group(1))
    if not origin or not dest:
        mt = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
        if mt:
            t_clean = H.unescape(mt.group(1))
            mod = re.search(r"—\s*([^|]+?)\s+to\s+([^|]+?)\s+Bus\s+Timetable", t_clean, re.I)
            if mod:
                origin = origin or clean(mod.group(1))
                dest = dest or clean(mod.group(2))

    # 3. Parse table rows: #, Stoppage, Up Time, Down Time
    stops = []
    m_tbl = re.search(r'<table[^>]*>(.*?)</table>', html_text, re.S | re.I)
    if m_tbl:
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m_tbl.group(1), re.S | re.I):
            tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S | re.I)
            if len(tds) >= 4:
                nm = clean(H.unescape(re.sub(r'<[^>]+>', ' ', tds[1])))
                ut = norm_time(H.unescape(re.sub(r'<[^>]+>', ' ', tds[2])))
                dt = norm_time(H.unescape(re.sub(r'<[^>]+>', ' ', tds[3])))
                if nm and nm != "#" and not STOP_NOISE_RE.search(nm):
                    stops.append({"name": nm, "up_time": ut, "down_time": dt})

    if stops:
        origin = origin or stops[0]["name"]
        dest = dest or stops[-1]["name"]
        dep = dep or stops[0]["up_time"]

    dn_cnt = sum(1 for s in stops if s["down_time"])
    if dn_cnt == 0:
        return None
    return {
        "source": "bussathi.in",
        "url": url,
        "bus_name": bus_name,
        "reg_no": reg_no,
        "origin": origin,
        "destination": dest,
        "departure_time": dep,
        "down_count": dn_cnt,
        "stoppages": stops,
    }


def parse_busgo(html_text, url):
    if not html_text:
        return None
    bus_name = ""
    reg_no = ""
    origin = ""
    dest = ""
    dep = ""

    mt = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
    if mt:
        t_clean = H.unescape(mt.group(1))
        m_head = re.search(r"^(.+?)\s+Bus\s+Timetable.*?–\s*(.+?)\s+to\s+(.+?)\s*\(([^)]+)\)", t_clean, re.I)
        if m_head:
            bus_name = clean(m_head.group(1))
            origin = clean(m_head.group(2))
            dest = clean(m_head.group(3))
            reg_no = norm_reg(m_head.group(4))

    # Extract explicit (non-estimated) down timeline items from primary return trip
    # First group by data-tl-trip; pick trip with most real data-stop-time entries
    down_by_trip = {}
    up_by_trip = {}
    for m in re.finditer(
        r'<div class="timeline-item([^"]*)"\s+data-tl-dir="(up|down)"\s+data-tl-trip="(\d+)"\s+data-stop-name="([^"]*)"\s+data-stop-time="([^"]*)"',
        html_text,
        re.S | re.I,
    ):
        cls_s, dr, tr_id, sname, stime = m.groups()
        sname = clean(H.unescape(sname))
        t_norm = norm_time(stime)
        if not sname or STOP_NOISE_RE.search(sname):
            continue
        target = up_by_trip if dr.lower() == "up" else down_by_trip
        target.setdefault(tr_id, []).append((sname, t_norm))

    if not down_by_trip:
        return None

    # Best return trip = trip with highest count of explicit non-empty times (tie-break lowest trip idx)
    best_tr = max(sorted(down_by_trip.keys(), key=int), key=lambda k: sum(1 for _, t in down_by_trip[k] if t))
    ret_list = down_by_trip[best_tr]
    dn_cnt = sum(1 for _, t in ret_list if t)
    if dn_cnt == 0:
        return None

    # Also capture primary up trip if available to help alignment
    up_list = up_by_trip.get("0") or (next(iter(up_by_trip.values())) if up_by_trip else [])
    if up_list and not dep:
        dep = next((t for _, t in up_list if t), "")

    # Store in reversed (origin->dest) stop order matching up trip so down_time maps cleanly by stop name
    stops = [{"name": sname, "up_time": "", "down_time": t} for sname, t in reversed(ret_list)]
    return {
        "source": "busgo.in",
        "url": url,
        "bus_name": bus_name,
        "reg_no": reg_no,
        "origin": origin or (up_list[0][0] if up_list else ret_list[-1][0]),
        "destination": dest or (up_list[-1][0] if up_list else ret_list[0][0]),
        "departure_time": dep,
        "down_count": dn_cnt,
        "stoppages": stops,
    }


def main():
    d = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buses = d["buses"] if isinstance(d, dict) else d

    # Index DB buses needing down_time (dn < len(sts))
    need_urls_wbbus = set()
    need_urls_bussathi = set()
    need_urls_busgo = set()
    need_regs = set()
    need_od = set()

    for b in buses:
        sts = b.get("stoppages") or []
        if len(sts) < 2:
            continue
        dn = sum(1 for s in sts if clean(s.get("down_time")))
        if dn < len(sts):
            r = norm_reg(b.get("reg_no"))
            if len(r) >= 6:
                need_regs.add(r)
            o, dst = norm_p(b.get("origin")), norm_p(b.get("destination"))
            if o and dst:
                need_od.add((o.split()[0], dst.split()[0]))
            u = clean(b.get("detail_url"))
            if "wbbus.in/bus/" in u:
                need_urls_wbbus.add(u.rstrip("/"))
            elif "bussathi.in/bus/" in u:
                need_urls_bussathi.add(u.rstrip("/"))
            elif "busgo.in/bus/" in u:
                need_urls_busgo.add(u.rstrip("/"))

    print(f"Target DB needs: regs={len(need_regs)}, direct wbbus={len(need_urls_wbbus)}, bussathi={len(need_urls_bussathi)}, busgo={len(need_urls_busgo)}")

    cache = {}
    if CACHE_FILE.exists():
        try:
            cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            cache = {}

    # 1. Collect wbbus candidate URLs from sitemap.xml
    wb_sm = fetch("https://wbbus.in/sitemap.xml", delay=0) or ""
    wb_all = [u.rstrip("/") for u in re.findall(r"<loc>(.*?)</loc>", wb_sm) if "/bus/" in u]
    wb_targets = set(need_urls_wbbus)
    for u in wb_all:
        slug = u.split("/bus/")[-1]
        alnum = re.sub(r"[^A-Z0-9]", "", slug.upper())
        if any(r in alnum for r in need_regs):
            wb_targets.add(u)
            continue
        parts = [p for p in slug.split("-") if p and not p.isdigit()]
        if len(parts) >= 3:
            # match any need_od pair appearing in slug
            stxt = " ".join(parts)
            if any(o in stxt and dst in stxt for o, dst in need_od):
                wb_targets.add(u)
    wb_todo = sorted(u for u in wb_targets if u not in cache)
    print(f"wbbus targets={len(wb_targets)} (to fetch={len(wb_todo)})")

    # 2. Collect ALL bussathi.in bus URLs (sitemap 1255 + direct)
    bs_sm = fetch("https://bussathi.in/sitemap.xml", delay=0) or ""
    bs_all = {u.rstrip("/") for u in re.findall(r"<loc>(.*?)</loc>", bs_sm) if "/bus/" in u}
    bs_all.update(need_urls_bussathi)
    bs_todo = sorted(u for u in bs_all if u not in cache)
    print(f"bussathi targets={len(bs_all)} (to fetch={len(bs_todo)})")

    # 3. Collect busgo.in targets (direct busgo URLs needing down_time + sitemap reg matches)
    bg_sm = fetch("https://busgo.in/sitemap-buses.xml", delay=0) or ""
    bg_all = [u.rstrip("/") for u in re.findall(r"<loc>(.*?)</loc>", bg_sm) if "/bus/" in u]
    bg_targets = set(need_urls_busgo)
    for u in bg_all:
        alnum = re.sub(r"[^A-Z0-9]", "", u.split("/bus/")[-1].upper())
        m = re.search(r"(?:WB|JH|BR|AS|OR|OD)[0-9]{2}[A-Z]{0,3}[0-9]{3,5}", alnum)
        if m and m.group(0) in need_regs:
            bg_targets.add(u)
    bg_todo = sorted(u for u in bg_targets if u not in cache)
    print(f"busgo targets={len(bg_targets)} (to fetch={len(bg_todo)})")

    def run_batch(urls, parser_fn, workers=6, delay=0.10, label="batch"):
        if not urls:
            return
        done = 0
        hits = 0
        def task(u):
            h = fetch(u, delay=delay)
            if not h:
                return (u, None)
            return (u, parser_fn(h, u))
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            for u, rec in ex.map(task, urls):
                cache[u] = rec if rec else False
                done += 1
                if rec:
                    hits += 1
                if done % 150 == 0:
                    CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
                    print(f"  [{label}] {done}/{len(urls)} fetched, with_down={hits}", flush=True)
        CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        print(f"  [{label}] DONE {done}/{len(urls)}, with_down={hits}", flush=True)

    run_batch(wb_todo, parse_wbbus, workers=4, delay=0.15, label="wbbus")
    run_batch(bs_todo, parse_bussathi, workers=6, delay=0.10, label="bussathi")
    run_batch(bg_todo, parse_busgo, workers=5, delay=0.12, label="busgo")

    records = [v for v in cache.values() if isinstance(v, dict) and v.get("down_count", 0) >= 1]
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(records)} records with down_time>=1 to {OUT_FILE}")


if __name__ == "__main__":
    main()
