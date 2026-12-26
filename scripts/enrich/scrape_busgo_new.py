#!/usr/bin/env python3
"""Resumable, checkpointed scraper for unseen registered buses on busgo.in.

Targets ONLY busgo.in/sitemap-buses.xml URLs whose WB/JH/BR/OR registration
number is NOT already present in data/busjatri_data.json, parses exact
BusJatri-compatible metadata + confirmed stop times + coordinates, and saves
checkpointed raw candidates to $TMPDIR/busgo_unseen_raw.json.

Usage:
  python3 scripts/enrich/scrape_busgo_new.py [--limit N] [--workers 4]
"""

import html as H
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
TMP_DIR = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
OUT_PATH = TMP_DIR / "busgo_unseen_raw.json"
PROG_PATH = TMP_DIR / "busgo_unseen_progress.json"

UA = "Mozilla/5.0 (Linux; Android 13) Chrome/120.0.0.0 Mobile Safari/537.36"
TIME_12H_RE = re.compile(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", re.I)
TIME_24H_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
_RESOLVED_ARG = []


def init_resolve():
    try:
        ip = socket.gethostbyname("busgo.in")
        if ip:
            _RESOLVED_ARG[:] = ["--resolve", f"busgo.in:443:{ip}"]
    except Exception:
        pass


def norm_key(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def clean(s):
    return re.sub(r"\s+", " ", H.unescape(str(s or ""))).strip()


def fetch_curl(url, timeout=30):
    cmd = ["curl", "-sSL", "--http1.1", "--retry", "3", "--retry-delay", "1", "-m", str(timeout)] + _RESOLVED_ARG + ["-A", UA, url]
    return subprocess.check_output(cmd, text=True, errors="ignore")


def fmt_24_to_12(t):
    t = clean(t)
    if not t:
        return ""
    if TIME_12H_RE.match(t):
        m = TIME_12H_RE.match(t)
        return f"{int(m.group(1))}:{m.group(2)} {m.group(3).upper()}"
    m = TIME_24H_RE.match(t)
    if not m:
        return ""
    h, mi = int(m.group(1)), int(m.group(2))
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return ""
    ap = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{mi:02d} {ap}"


def to_min(t):
    m = TIME_12H_RE.match(clean(t))
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).upper()
    if ap == "AM":
        h = 0 if h == 12 else h
    else:
        h = 12 if h == 12 else h + 12
    return h * 60 + mi


def parse_busgo_page(url, html_text):
    """Parse one busgo.in/bus/<slug> page into structured candidate dict."""
    m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, re.S)
    bus_name = clean(re.sub(r"<[^>]+>", " ", m_h1.group(1))) if m_h1 else ""
    if not bus_name:
        return None

    pills = [clean(re.sub(r"<[^>]+>", " ", p)) for p in re.findall(r'<span class="type-pill[^"]*">(.*?)</span>', html_text, re.S)]

    places = []
    for pm in re.findall(r'<span class="route-summary-place">(.*?)</span>\s*</div>', html_text, re.S):
        no_bn = re.sub(r'<span[^>]*lang="bn"[^>]*>.*?</span>', "", pm, flags=re.S)
        places.append(clean(re.sub(r"<[^>]+>", " ", no_bn)))
    if len(places) < 2 or not places[0] or not places[1]:
        return None
    origin, destination = places[0], places[1]

    reg_no = ""
    agency = ""
    for row in re.findall(r'<div class="bd-row2-label">(.*?)</div>\s*<div class="bd-row2-value[^"]*">(.*?)</div>', html_text, re.S):
        lbl = clean(re.sub(r"<[^>]+>", " ", row[0])).lower()
        val = clean(re.sub(r"<[^>]+>", " ", row[1]))
        if "registration" in lbl:
            reg_no = re.sub(r"[^A-Z0-9]", "", val.upper())
        elif "agency" in lbl or "operator" in lbl:
            agency = val

    fare = ""
    m_fare = re.search(r'<div class="bd-stat is-fare">.*?<div class="bd-stat-value">(.*?)</div>', html_text, re.S)
    if m_fare:
        fare = clean(re.sub(r"<[^>]+>", " ", m_fare.group(1))).lstrip("~").strip()

    # Extract trip-0 up timeline items cleanly
    items_raw = []
    for blk in re.finditer(
        r'<div class="timeline-item[^"]*"\s+data-tl-dir="(up|down)"\s+data-tl-trip="(\d+)"\s+'
        r'data-stop-name="([^"]*)"\s+data-stop-time="([^"]*)"\s+data-lat="([^"]*)"\s+data-lng="([^"]*)"',
        html_text,
        re.S,
    ):
        tdir, trip_idx, sname, stime, slat, slng = blk.groups()
        sname = clean(sname)
        if not sname:
            continue
        items_raw.append((tdir, int(trip_idx), sname, fmt_24_to_12(stime), slat.strip(), slng.strip()))

    up_stops = [x for x in items_raw if x[0] == "up" and x[1] == 0]
    down_stops = [x for x in items_raw if x[0] == "down" and x[1] == 0]
    if len(up_stops) < 2:
        return None

    down_map = {}
    for _, _, sn, dt, _, _ in down_stops:
        if dt and norm_key(sn) not in down_map:
            down_map[norm_key(sn)] = dt

    stoppages = []
    coords_found = {}
    for idx, (_, _, sn, ut, lat, lng) in enumerate(up_stops, 1):
        stoppages.append({
            "no": idx,
            "name": sn,
            "up_time": ut,
            "down_time": down_map.get(norm_key(sn), ""),
        })
        if lat and lng:
            try:
                coords_found[sn] = {"lat": float(lat), "lon": float(lng)}
            except ValueError:
                pass

    dep = stoppages[0]["up_time"]
    arr = stoppages[-1]["up_time"]
    if not dep:
        return None

    # Determine bus_type cleanly
    pill_txt = " ".join(pills).lower()
    up_name = bus_name.upper()
    if any(k in up_name for k in ("SBSTC", "NBSTC", "WBTC", "CSTC")):
        corp = next(k for k in ("SBSTC", "NBSTC", "WBTC", "CSTC") if k in up_name)
        bus_type = f"Government - {corp}" + (" AC" if "ac" in pill_txt and "non" not in pill_txt else "")
        agency = corp
    elif "volvo" in pill_txt or "volvo" in up_name:
        bus_type = "Private - AC Volvo"
    elif "ac" in pill_txt and "non" not in pill_txt:
        bus_type = "Private - AC"
    else:
        bus_type = "Private - NON AC"

    return {
        "bus_name": bus_name,
        "reg_no": reg_no,
        "operator": agency or "—",
        "bus_type": bus_type,
        "origin": origin,
        "destination": destination,
        "departure_time": dep,
        "arrival_time": arr,
        "fare": fare,
        "stoppages": stoppages,
        "coords": coords_found,
        "detail_url": url,
        "source": "busgo.in",
    }


def main():
    limit = None
    workers = 2
    args = sys.argv[1:]
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    if "--workers" in args:
        workers = int(args[args.index("--workers") + 1])

    init_resolve()
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    bj_regs = {norm_key(b.get("reg_no")) for b in data["buses"] if b.get("reg_no") and len(norm_key(b.get("reg_no"))) >= 6}

    print("Fetching busgo.in/sitemap-buses.xml ...")
    sm_xml = fetch_curl("https://busgo.in/sitemap-buses.xml", timeout=30)
    bg_urls = re.findall(r"<loc>([^<]+)</loc>", sm_xml)

    candidates = []
    for u in bg_urls:
        sl = u.rstrip("/").split("/")[-1]
        sl_no_id = re.sub(r"-\d+$", "", sl)
        m = re.search(r"-((?:wb|wg|jh|br|or)[a-z0-9-]{4,12})$", sl_no_id, re.I)
        if m and norm_key(m.group(1)) not in bj_regs:
            candidates.append(u)

    if limit:
        candidates = candidates[:limit]

    # Resume checkpoint support
    done_map = {}
    if PROG_PATH.exists():
        try:
            done_map = json.loads(PROG_PATH.read_text(encoding="utf-8"))
        except Exception:
            done_map = {}

    todo = [u for u in candidates if u not in done_map]
    print(f"Unseen reg_no URLs: {len(candidates)} | already cached: {len(candidates) - len(todo)} | to fetch: {len(todo)}")

    def work(u):
        time.sleep(0.65 if workers == 1 else 0.35)
        try:
            h = fetch_curl(u, timeout=30)
            if not h or "<h1" not in h:
                return u, "__ERR__"
            parsed = parse_busgo_page(u, h)
            return u, parsed
        except Exception:
            return u, "__ERR__"

    done_cnt = 0
    err_cnt = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(work, u) for u in todo]
        for fut in as_completed(futs):
            u, parsed = fut.result()
            if parsed == "__ERR__":
                err_cnt += 1
            else:
                done_map[u] = parsed
            done_cnt += 1
            if done_cnt % 40 == 0:
                PROG_PATH.write_text(json.dumps(done_map, ensure_ascii=False), encoding="utf-8")
                valid_so_far = sum(1 for v in done_map.values() if isinstance(v, dict))
                print(f"  progress: {done_cnt}/{len(todo)} fetched | valid: {valid_so_far} | err: {err_cnt}")

    PROG_PATH.write_text(json.dumps(done_map, ensure_ascii=False), encoding="utf-8")
    valid = [done_map[u] for u in candidates if isinstance(done_map.get(u), dict)]
    OUT_PATH.write_text(json.dumps(valid, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"DONE: {len(valid)} valid parsed buses (errs={err_cnt}) written to {OUT_PATH}")


if __name__ == "__main__":
    main()
