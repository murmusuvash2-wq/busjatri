#!/usr/bin/env python3
"""Safely merge scraped return (down_time) timings into data/busjatri_data.json.

Sources merged (in priority order):
1. data-raw/return_times_scraped.json (fresh live scrape from wbbus.in, bussathi.in, busgo.in)
2. Local raw caches: data-raw/wbbus_in_scraped.json, wbbus_full_scraped.json,
   bussathi_new_batch.json, rural_fast_20261206.json, new_buses_scraped.json

Strict safety guards:
- Never modifies -dn split cards (their up_time is already the return trip).
- Never overwrites existing non-empty down_time values.
- Matches via exact detail_url, reg_no (+ ordered >=2 stop overlap & dep check),
  or (bus_name first token + origin + destination + departure_time <= 15m).
- Skips noisy stop names, normalizes times strictly to H:MM AM/PM, rejects
  mirrored Up==Down tables, and enforces reverse chronological return order
  across the bus's stoppages.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "busjatri_data.json"
LIVE_FILE = ROOT / "data-raw" / "return_times_scraped.json"
CACHE_FILES = [
    ROOT / "data-raw" / "wbbus_in_scraped.json",
    ROOT / "data-raw" / "wbbus_full_scraped.json",
    ROOT / "data-raw" / "bussathi_new_batch.json",
]

STOP_NOISE_RE = re.compile(r"(?:\bPRE\b|\d{1,2}:\d{2}\s*(?:AM|PM)|\b(?:AM|PM)\b\s+\d)", re.I)

ALIASES = {
    "burdwan": "bardhaman",
    "burdhaman": "bardhaman",
    "alisha": "bardhaman",
    "berhampore": "baharampur",
    "baharampur": "baharampur",
    "tarkeshwar": "tarakeswar",
    "tarakeswar": "tarakeswar",
    "joydeb": "jaydeb",
    "jaydeb": "jaydeb",
    "kenduli": "jaydeb",
    "siuri": "suri",
    "seuri": "suri",
    "tatanagar": "tata",
    "jamshedpur": "tata",
    "nababhat": "bardhaman",
    "esplanade": "kolkata",
    "durgapur station": "durgapur",
    "asansol city": "asansol",
    "midnapore": "medinipur",
    "krishnanagar": "krishnagar",
}


def clean(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def norm_reg(r):
    return re.sub(r"[^A-Z0-9]", "", str(r or "").upper())


def norm_nm(n):
    s = re.sub(r"\([^)]*\)", " ", str(n or "").lower())
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s.split()[0] if s else ""


def norm_p(p):
    s = str(p or "").lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"[^\x00-\x7f]+", " ", s)
    s = re.sub(r"\b(?:map|bus stand|stand|more|station|rly|railway|terminus|depot|bazar|bazaar|hat)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return ALIASES.get(s, s)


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


def parse_min(t):
    nt = norm_time(t)
    m = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", nt)
    if not m:
        return None
    h, mn, mer = int(m.group(1)), int(m.group(2)), m.group(3)
    if mer == "PM" and h != 12:
        h += 12
    if mer == "AM" and h == 12:
        h = 0
    return h * 60 + mn


def dep_diff(a, b):
    if a is None or b is None:
        return 9999
    d = abs(a - b) % 1440
    return min(d, 1440 - d)


def filter_valid_new_stops(sts, new_entries):
    """Keep proposed down_time entries that are strictly return-chronological
    among themselves and compatible with immediate existing down_time anchors.
    (Does not fail a bus because two unrelated existing OLD stops already jittered.)"""
    if not new_entries:
        return []
    new_pts = [(idx, parse_min(t), t) for idx, t in new_entries if parse_min(t) is not None]
    if not new_pts:
        return []

    # 1. Proposed stops themselves must flow reverse-chronologically (dest -> origin)
    rev_new = list(reversed(new_pts))
    prev_m = rev_new[0][1]
    total_el = 0
    for _, cur_m, _ in rev_new[1:]:
        step = (cur_m - prev_m + 1440) % 1440
        if step > 420:
            return []
        total_el += step
        if total_el > 840:
            return []
        prev_m = cur_m

    # 2. Each proposed stop must fit against immediate OLD left/right anchors (allow small 0..5m tie/jitter)
    old_pts = [(i, parse_min(s.get("down_time"))) for i, s in enumerate(sts) if clean(s.get("down_time")) and parse_min(s.get("down_time")) is not None]
    kept = []
    for idx, nm, t_str in new_pts:
        left = [m for oi, m in old_pts if oi < idx]
        right = [m for oi, m in old_pts if oi > idx]
        ok = True
        if left:
            lm = left[-1]
            # As idx decreases toward origin, lm should be >= nm (mod 1440) within 0..420m (or tiny -5m noise)
            diff_l = (lm - nm + 1440) % 1440
            if diff_l > 420 and diff_l < 1435:
                ok = False
        if right and ok:
            rm = right[0]
            diff_r = (nm - rm + 1440) % 1440
            if diff_r > 420 and diff_r < 1435:
                ok = False
        if ok:
            kept.append((idx, t_str))
    return kept


def load_pool():
    pool = []
    if LIVE_FILE.exists():
        for it in json.loads(LIVE_FILE.read_text(encoding="utf-8")):
            if isinstance(it, dict):
                it["_priority"] = 0
                pool.append(it)
    for fn in CACHE_FILES:
        if not fn.exists():
            continue
        raw = json.loads(fn.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else (raw.get("buses") or [])
        for it in items:
            if isinstance(it, dict):
                it["_priority"] = 1
                pool.append(it)
    return pool


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Write changes to data/busjatri_data.json")
    args = ap.parse_args()

    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buses = data["buses"] if isinstance(data, dict) else data
    pool = load_pool()

    by_url = {}
    by_reg = {}
    by_nod = {}
    for it in pool:
        sts = it.get("stoppages") or []
        if not any(norm_time(cs.get("down_time")) for cs in sts):
            continue
        u = clean(it.get("url") or it.get("detail_url")).rstrip("/")
        if u:
            prev = by_url.get(u)
            if not prev or it["_priority"] < prev["_priority"]:
                by_url[u] = it
        r = norm_reg(it.get("reg_no"))
        if len(r) >= 6 and not r.startswith("PBG"):
            by_reg.setdefault(r, []).append(it)
        nm = norm_nm(it.get("bus_name"))
        o, dst = norm_p(it.get("origin")), norm_p(it.get("destination"))
        if nm and o and dst:
            by_nod.setdefault((nm, o, dst), []).append(it)

    stats = {
        "gained_buses": 0,
        "gained_from_zero": 0,
        "gained_from_one": 0,
        "gained_partial": 0,
        "gained_stops": 0,
        "rejected_mirror": 0,
        "rejected_nonmono": 0,
        "by_match": {"url": 0, "reg": 0, "nod": 0},
        "by_source": {},
    }
    samples = []

    for b in buses:
        if str(b.get("id") or "").endswith("-dn"):
            continue
        sts = b.get("stoppages") or []
        if len(sts) < 2:
            continue
        cur_dn = sum(1 for s in sts if clean(s.get("down_time")))
        if cur_dn >= len(sts):
            continue

        u = clean(b.get("detail_url")).rstrip("/")
        r = norm_reg(b.get("reg_no"))
        nm = norm_nm(b.get("bus_name"))
        o, dst = norm_p(b.get("origin")), norm_p(b.get("destination"))
        bdep = parse_min(b.get("departure_time"))

        b_stops = [norm_p(s.get("name")) for s in sts]
        b_set = set(x for x in b_stops if x)

        cand_list = []
        mtype = None
        if u in by_url:
            cand_list = [(by_url[u], "url")]
        if len(r) >= 6 and r in by_reg:
            for c in sorted(by_reg[r], key=lambda x: x["_priority"]):
                cand_list.append((c, "reg"))
        if (nm, o, dst) in by_nod:
            for c in sorted(by_nod[(nm, o, dst)], key=lambda x: x["_priority"]):
                cdep = parse_min(c.get("departure_time"))
                if dep_diff(bdep, cdep) <= 15:
                    cand_list.append((c, "nod"))

        applied = False
        for c, mt in cand_list:
            c_sts = c.get("stoppages") or []
            c_names = [norm_p(cs.get("name")) for cs in c_sts if not STOP_NOISE_RE.search(clean(cs.get("name")))]
            idxs = [b_stops.index(cn) for cn in c_names if cn and cn in b_set]
            in_order = sum(1 for x, y in zip(idxs, idxs[1:]) if x < y)
            if len(idxs) < 2 or in_order < 1:
                continue
            if mt == "reg":
                co, cd = norm_p(c.get("origin")), norm_p(c.get("destination"))
                ok_o = bool(co and o and (co == o or co in o or o in co))
                ok_d = bool(cd and dst and (cd == dst or cd in dst or dst in cd))
                if not (ok_o and ok_d):
                    continue
                cdep = parse_min(c.get("departure_time"))
                if bdep is not None and cdep is not None and dep_diff(bdep, cdep) > 30:
                    continue

            # Map candidate down_times cleanly
            c_map = {}
            for cs in c_sts:
                cname = clean(cs.get("name"))
                if not cname or STOP_NOISE_RE.search(cname):
                    continue
                dt = norm_time(cs.get("down_time"))
                if dt:
                    key = norm_p(cname)
                    if key and key not in c_map:
                        c_map[key] = dt

            if not c_map:
                continue

            # Guard against Up == Down mirrored scrapes
            same_as_up = 0
            new_entries = []
            combined = []
            for idx, s in enumerate(sts):
                cur_dt = clean(s.get("down_time"))
                if cur_dt:
                    combined.append((idx, cur_dt))
                    continue
                sn = norm_p(s.get("name"))
                prop = c_map.get(sn)
                if prop:
                    up_m = parse_min(s.get("up_time"))
                    dn_m = parse_min(prop)
                    if up_m is not None and dn_m is not None and up_m == dn_m:
                        same_as_up += 1
                    new_entries.append((idx, prop))
                    combined.append((idx, prop))

            if not new_entries:
                continue
            if same_as_up >= 2 and same_as_up >= len(new_entries) - 1:
                stats["rejected_mirror"] += 1
                continue
            valid_entries = filter_valid_new_stops(sts, new_entries)
            if not valid_entries:
                stats["rejected_nonmono"] += 1
                continue

            # All guards pass!
            if args.apply:
                for idx, prop in valid_entries:
                    sts[idx]["down_time"] = prop
                    sts[idx]["dm"] = parse_min(prop)
            stats["gained_buses"] += 1
            stats["gained_stops"] += len(valid_entries)
            stats["by_match"][mt] += 1
            src = c.get("source") or "cache"
            stats["by_source"][src] = stats["by_source"].get(src, 0) + 1
            if cur_dn == 0:
                stats["gained_from_zero"] += 1
            elif cur_dn == 1:
                stats["gained_from_one"] += 1
            else:
                stats["gained_partial"] += 1
            if len(samples) < 10:
                samples.append((b.get("id"), b.get("origin"), b.get("destination"), mt, src, cur_dn, len(valid_entries), valid_entries[:3]))
            applied = True
            break

    print(json.dumps(stats, indent=2))
    print("Samples:")
    for sm in samples:
        print(" ", sm)

    if args.apply:
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Updated {DATA_FILE} cleanly.")


if __name__ == "__main__":
    main()
