#!/usr/bin/env python3
"""Comprehensive, non-destructive BusJatri dataset cleaner & deduplicator.

Fixes:
1. Exact / short-vs-long / generic-route / confirmed 12h AM-PM duplicate merges
   (preserving reg_no, operator, best bus_name, and richest stoppages).
2. 24-hour HH:MM -> 12h AM/PM conversion.
3. Shyamoli stop[0] AM/PM alignment with departure_time, and remaining dep/arr mismatches.
4. Non-decreasing up_time repair (clear only minimal monotonic outlier stops) and
   descending-return down_time inverted sub-block reversal / cleanup.
5. Truncated unclosed '(' names, dirty trailing 'and'/'-' scraper names, and duplicate
   internal stops inside a single bus.
6. Confirmed stop_coords.json homonym repair using data/stop_homonyms.json
   (e.g. Ramchandrapur -> Santuri Purulia 723142, Bishnupur South 24 Pgs homonym, etc.).
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "busjatri_data.json"
COORDS_FILE = ROOT / "data" / "stop_coords.json"
HOMONYMS_FILE = ROOT / "data" / "stop_homonyms.json"


def parse_time(t):
    if not t or not isinstance(t, str):
        return None
    s = t.strip().upper().replace(".", ":")
    m = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", s)
    if not m:
        return None
    h, mn, ap = int(m.group(1)), int(m.group(2)), m.group(3)
    if h < 1 or h > 12 or mn < 0 or mn > 59:
        return None
    h = (0 if h == 12 else h) if ap == "AM" else (12 if h == 12 else h + 12)
    return h * 60 + mn


def fmt_time(mins):
    mins = mins % 1440
    h24, mn = divmod(mins, 60)
    ap = "AM" if h24 < 12 else "PM"
    h12 = h24 % 12
    if h12 == 0:
        h12 = 12
    return f"{h12}:{mn:02d} {ap}"


def hhmm24_to_12(val):
    if not val or not isinstance(val, str):
        return val
    m = re.match(r"^(\d{1,2}):(\d{2})$", val.strip())
    if not m:
        return val
    h, mn = int(m.group(1)), int(m.group(2))
    if 0 <= h <= 23 and 0 <= mn <= 59:
        return fmt_time(h * 60 + mn)
    return val


STAND_MAP = {
    "nababhat": "bardhaman",
    "alisha": "bardhaman",
    "tinkonia": "bardhaman",
    "ullash": "bardhaman",
    "burdwan": "bardhaman",
    "barddhaman": "bardhaman",
    "mango": "tatanagar",
    "jamshedpur": "tatanagar",
    "esplanade": "kolkata",
    "dharmatala": "kolkata",
    "babughat": "kolkata",
    "durgapur station": "durgapur",
    "durgapur city center": "durgapur",
    "durgapur city centre": "durgapur",
    "benachity": "durgapur",
    "prantika": "durgapur",
    "medinipur": "midnapore",
    "midnapur": "midnapore",
    "siuri": "suri",
    "banduan": "bandwan",
    "tarakeswar": "tarkeshwar",
    "tarakeshwar": "tarkeshwar",
    "arambag": "arambagh",
}


def norm_place(s):
    s = (s or "").lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(
        r"\b(bus stand|central bus stand|alisha bus stand|stand|station|more|bazar|bazaar|city center|city centre|esplanade|new bus stand|old bus stand|terminus)\b",
        " ",
        s,
    )
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return STAND_MAP.get(s, s)


def route_code_key(s):
    up = (s or "").upper().strip()
    m = re.match(
        r"^(?:WBTC\s+|CSTC\s+|ROUTE\s+)?((?:AC|VS|MW|MX|DN|EB|JM|KB|KT|ST|SD|L|C|E|M|S|T)[-\s]?\d+[A-Z]?(?:/\d+)?|\d+[A-Z]{0,2}(?:/\d+)?)(?:\s|$)",
        up,
    )
    if m and any(ch.isdigit() for ch in m.group(1)):
        return "rte:" + re.sub(r"[^A-Z0-9]", "", m.group(1)).lower()
    return None


def norm_name(s):
    rc = route_code_key(s)
    if rc:
        return rc
    s = (s or "").lower()
    s = re.sub(r"\([^)]*$", " ", s)
    s = re.sub(
        r"\b(bus|express|service|travels|travel|paribahan|non ac|ac|seating|seater|sleeper|private|govt|gov|super|fast|mail|deluxe|volvo|new|route|wb|special|coach)\b",
        " ",
        s,
    )
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def norm_reg(r):
    if not r or re.search(r"[&/]|\bor\b", r, re.I):
        return ""
    s = re.sub(r"[^A-Z0-9]", "", r.upper())
    s = re.sub(r"TYPE$", "", s)
    if s in ("NONUMBER", "UNKNOWN", "SBSTC", "WBEXPRESSNEW"):
        return ""
    if len(s) >= 6 and len(s) <= 12 and any(c.isdigit() for c in s):
        return s
    return ""


def reg_tokens(b):
    """Extract normalized reg numbers and 4-digit registration digits from reg_no + id."""
    r = re.sub(r"[^A-Z0-9]", "", (b.get("reg_no") or "").upper())
    r = re.sub(r"TYPE$", "", r)
    if r in ("NONUMBER", "UNKNOWN", "SBSTC", "WBEXPRESSNEW"):
        r = ""
    four = set()
    if len(r) >= 4 and r[-4:].isdigit():
        four.add(r[-4:])
    # Catch dual-reg whereismybus IDs like kangsabati-wb55a4296-or-kangsabati-wb55a4949-...
    for m in re.findall(r"(?:wb|jh|br|od)\d{2}[a-z]{0,2}(\d{4})", b.get("id", "").lower()):
        four.add(m)
    for m in re.findall(r"-(\d{4})(?:-\d+|$)", b.get("id", "")):
        if int(m) >= 500:  # avoid short route seq ids like -0, -1, -30
            four.add(m)
    return r, four


def is_generic_route_name(n, o0, d0):
    nl = (n or "").lower()
    if o0 and o0 in nl and ((d0 and d0 in nl) or nl.endswith(" bus")):
        st = re.sub(
            r"\b(" + re.escape(o0) + (r"|" + re.escape(d0) if d0 else "") +
            r"|bus|to|station|central|stand|more|city|center|express|ac|non|premium|new)\b",
            " ",
            nl,
        )
        return len(re.sub(r"[^a-z0-9]+", " ", st).strip()) <= 2
    return False


def bus_quality_score(b):
    bid = b.get("id", "")
    bn = b.get("bus_name", "")
    reg = norm_reg(b.get("reg_no", ""))
    stops = b.get("stoppages") or []
    timed_stops = sum(1 for s in stops if (s.get("up_time") or "").strip())
    down_stops = sum(1 for s in stops if (s.get("down_time") or "").strip())
    score = len(stops) * 10 + timed_stops * 25 + down_stops * 10
    if reg:
        score += 500
    if "(" in bn and ")" not in bn:
        score -= 100
    if re.search(r"\sBus$", bn, re.I):
        score -= 300
    if bid.endswith("-2") or bid.endswith("-3"):
        score -= 50
    if bid.startswith("wbtc-gov-"):
        score += 40
    if b.get("departure_time"):
        score += 150
    if b.get("arrival_time"):
        score += 80
    return score


def clean_bus_name(bn):
    s = (bn or "").strip()
    if not s:
        return s
    # Unclosed trailing bracket like "(SRI RAM" vs "TIRUMALA (BIBEK"
    if s.startswith("(") and ")" not in s:
        s = s[1:].strip()
    elif "(" in s and ")" not in s:
        s = s + ")"
    # Remove truncated " 7004 and" / " 4949 and" / trailing "-"
    s = re.sub(r"\s+\d{3,4}\s+and$", "", s, flags=re.I).strip()
    s = re.sub(r"[-–]\s*$", "", s).strip()
    # Simplify "Kangsabati- or Kangsabati-WB55A4949" -> "Kangsabati" (if reg is already known/separate)
    m = re.match(r"^([A-Za-z][A-Za-z\s]{2,25})[-–]\s+or\s+\1", s, re.I)
    if m:
        s = m.group(1).strip()
    return s


def lis_keep_indices(vals):
    """Longest non-decreasing subsequence indices (handles optional midnight wrap cleanly)."""
    n = len(vals)
    if n <= 1:
        return set(range(n))
    # Linearize across single midnight boundary if needed
    adj = [vals[0]]
    wraps = 0
    for i in range(1, n):
        v = vals[i] + wraps * 1440
        if v < adj[-1] and (adj[-1] % 1440) >= 18 * 60 and vals[i] <= 9 * 60 and wraps == 0:
            wraps += 1
            v += 1440
        adj.append(v)

    dp = [1] * n
    parent = [-1] * n
    for i in range(n):
        for j in range(i):
            if adj[j] <= adj[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                parent[i] = j
    best_end = max(range(n), key=lambda k: (dp[k], k == 0))
    keep = set()
    cur = best_end
    while cur != -1:
        keep.add(cur)
        cur = parent[cur]
    return keep


def repair_bus_timings(b, stats):
    # 1. Convert 24h HH:MM -> 12h AM/PM
    for fld in ("departure_time", "arrival_time"):
        old = b.get(fld, "")
        new = hhmm24_to_12(old)
        if new != old:
            b[fld] = new
            stats["hhmm24_fixed"] += 1
    for st in b.get("stoppages") or []:
        for fld in ("up_time", "down_time"):
            old = st.get(fld, "")
            new = hhmm24_to_12(old)
            if new != old:
                st[fld] = new
                stats["hhmm24_fixed"] += 1

    stops = b.get("stoppages") or []
    dep = parse_time(b.get("departure_time", ""))
    arr = parse_time(b.get("arrival_time", ""))

    # 2. Align Shyamoli stop[0].up_time when 12h flipped vs dep, OR PM dep clone with AM stop[0]
    if stops:
        s0_up = parse_time(stops[0].get("up_time", ""))
        if dep is not None and s0_up is not None and abs(dep - s0_up) == 720:
            if b.get("id", "").startswith("shyamoli-"):
                stops[0]["up_time"] = b["departure_time"]
                stats["ampm_fixed"] += 1
            elif dep >= 720 and s0_up < 720 and (arr is None or arr < dep):
                # AM morning bus whose top-level departure_time accidentally says PM
                b["departure_time"] = stops[0]["up_time"]
                dep = s0_up
                stats["ampm_fixed"] += 1
            elif b.get("id", "").startswith(("nbstc-", "wbtc-", "sbstc-")) and dep >= 720 and s0_up < 720:
                stops[0]["up_time"] = b["departure_time"]
                stats["ampm_fixed"] += 1
        elif dep is not None and stops[0].get("up_time", "") == "":
            pass

        sn_up = parse_time(stops[-1].get("up_time", ""))
        if arr is not None and sn_up is not None and abs(arr - sn_up) == 720 and dep is not None:
            # Keep whichever makes duration <= 12h reasonable when possible
            d_arr = (arr - dep) % 1440
            d_sn = (sn_up - dep) % 1440
            if d_arr < d_sn and d_arr > 0:
                stops[-1]["up_time"] = b["arrival_time"]
                stats["ampm_fixed"] += 1
            elif d_sn < d_arr and d_sn > 0:
                b["arrival_time"] = stops[-1]["up_time"]
                arr = sn_up
                stats["ampm_fixed"] += 1

    # 3. Repair non-monotonic up_time outliers (using LIS keeping stop[0] anchor if matching dep)
    timed_idx = [(idx, parse_time(st.get("up_time", ""))) for idx, st in enumerate(stops)]
    timed_idx = [(idx, val) for idx, val in timed_idx if val is not None]
    if len(timed_idx) >= 2:
        vals = [v for _, v in timed_idx]
        keep_pos = lis_keep_indices(vals)
        if len(keep_pos) < len(timed_idx):
            # If stop[0] was dropped only because dep>stop[1] weirdness vs stop[1] typo, check dep agreement
            if 0 not in keep_pos and dep is not None and vals[0] == dep and timed_idx[0][0] == 0:
                # Re-run LIS forcing index 0 in
                rem = [(idx, val) for pos, (idx, val) in enumerate(timed_idx) if pos == 0 or val >= vals[0]]
                keep_vals = lis_keep_indices([v for _, v in rem])
                kept_indices = {rem[p][0] for p in keep_vals}
            else:
                kept_indices = {timed_idx[p][0] for p in keep_pos}
            for idx, _ in timed_idx:
                if idx not in kept_indices:
                    stops[idx]["up_time"] = ""
                    stats["up_outliers_cleared"] += 1

    # 4. Repair descending-overall down_time where contiguous small sub-blocks were sorted ascending!
    dn_idx = [(idx, parse_time(st.get("down_time", ""))) for idx, st in enumerate(stops)]
    dn_idx = [(idx, val) for idx, val in dn_idx if val is not None]
    if len(dn_idx) >= 3 and dn_idx[0][1] > dn_idx[-1][1]:
        # Iteratively detect small ascending inversion runs inside descending sequence and reverse them if bounded cleanly
        changed = True
        while changed:
            changed = False
            dn_idx = [(idx, parse_time(st.get("down_time", ""))) for idx, st in enumerate(stops) if parse_time(st.get("down_time", "")) is not None]
            for pos in range(1, len(dn_idx)):
                if dn_idx[pos][1] > dn_idx[pos - 1][1]:
                    # Ignore midnight crossing
                    if dn_idx[pos - 1][1] <= 360 and dn_idx[pos][1] >= 1140:
                        continue
                    # Find extent of ascending run starting at pos-1
                    end = pos
                    while end + 1 < len(dn_idx) and dn_idx[end + 1][1] >= dn_idx[end][1]:
                        end += 1
                    start = pos - 1
                    # Also check if sub-run reversed makes sequence smooth between left & right neighbors
                    left_ok = (start == 0) or (dn_idx[start - 1][1] >= dn_idx[end][1])
                    right_ok = (end == len(dn_idx) - 1) or (dn_idx[start][1] >= dn_idx[end + 1][1])
                    if left_ok and right_ok and (end - start) <= 6:
                        sub_vals = [stops[dn_idx[k][0]]["down_time"] for k in range(start, end + 1)]
                        sub_vals.reverse()
                        for off, k in enumerate(range(start, end + 1)):
                            stops[dn_idx[k][0]]["down_time"] = sub_vals[off]
                        stats["down_blocks_reversed"] += 1
                        changed = True
                        break
                    else:
                        # Cannot safely reverse: clear single stray inversion element
                        bad_idx = dn_idx[pos][0] if (pos + 1 < len(dn_idx) and dn_idx[pos - 1][1] >= dn_idx[pos + 1][1]) else dn_idx[pos - 1][0]
                        stops[bad_idx]["down_time"] = ""
                        stats["down_outliers_cleared"] += 1
                        changed = True
                        break


def merge_pair(keep, drop):
    if not norm_reg(keep.get("reg_no", "")) and norm_reg(drop.get("reg_no", "")):
        keep["reg_no"] = drop["reg_no"]
    if (not keep.get("operator") or keep.get("operator") in ("—", "-")) and drop.get("operator") not in (None, "", "—", "-"):
        keep["operator"] = drop["operator"]
    if not keep.get("departure_time") and drop.get("departure_time"):
        keep["departure_time"] = drop["departure_time"]
    if not keep.get("arrival_time") and drop.get("arrival_time"):
        keep["arrival_time"] = drop["arrival_time"]
    # Copy known stop times on exact same stop name if missing in keeper
    drop_map = {s["name"].strip().lower(): s for s in (drop.get("stoppages") or []) if s.get("name")}
    for s in keep.get("stoppages") or []:
        k = (s.get("name") or "").strip().lower()
        ds = drop_map.get(k)
        if ds:
            if not (s.get("up_time") or "").strip() and (ds.get("up_time") or "").strip():
                s["up_time"] = ds["up_time"]
            if not (s.get("down_time") or "").strip() and (ds.get("down_time") or "").strip():
                s["down_time"] = ds["down_time"]


def find_duplicate_drops(buses):
    by_ncor = defaultdict(list)
    for idx, b in enumerate(buses):
        nc = (norm_place(b.get("origin")), norm_place(b.get("destination")))
        by_ncor[nc].append(idx)

    dropped = set()
    merges = []

    for nc, idxs in by_ncor.items():
        if len(idxs) < 2 or not nc[0] or not nc[1]:
            continue
        o0, d0 = nc[0].split()[0], nc[1].split()[0]
        # Sort by quality descending so best keeper always stays first
        idxs_sorted = sorted(idxs, key=lambda i: bus_quality_score(buses[i]), reverse=True)
        for p_a in range(len(idxs_sorted)):
            ia = idxs_sorted[p_a]
            if ia in dropped:
                continue
            ba = buses[ia]
            na, nna = (ba.get("bus_name") or "").strip(), norm_name(ba.get("bus_name"))
            ta = parse_time(ba.get("departure_time", ""))
            ra = norm_reg(ba.get("reg_no", ""))
            ga = is_generic_route_name(na, o0, d0)

            for p_b in range(p_a + 1, len(idxs_sorted)):
                ib = idxs_sorted[p_b]
                if ib in dropped:
                    continue
                bb = buses[ib]
                nb, nnb = (bb.get("bus_name") or "").strip(), norm_name(bb.get("bus_name"))
                tb = parse_time(bb.get("departure_time", ""))
                rb = norm_reg(bb.get("reg_no", ""))
                gb = is_generic_route_name(nb, o0, d0)

                same_exact = na.lower() == nb.lower()
                is_ac_a = ("ac" in (ba.get("bus_type") or "").lower() or "(ac" in na.lower()) and "non" not in (ba.get("bus_type") or "").lower()
                is_ac_b = ("ac" in (bb.get("bus_type") or "").lower() or "(ac" in nb.lower()) and "non" not in (bb.get("bus_type") or "").lower()
                if is_ac_a != is_ac_b:
                    continue
                r1_full, f1 = reg_tokens(ba)
                r2_full, f2 = reg_tokens(bb)
                shared_four = bool(f1 and f2 and (f1 & f2))
                if ra and rb and ra != rb and not shared_four:
                    continue
                if r1_full and r2_full and f1 and f2 and not (f1 & f2):
                    continue
                rca, rcb = route_code_key(na), route_code_key(nb)
                if rca or rcb:
                    wbtc_pair = (rca is not None and rca == rcb)
                    short_long = (not same_exact) and wbtc_pair
                else:
                    wbtc_pair = False
                    sbstc_pair = na.upper().startswith("SBSTC") and nb.upper().startswith("SBSTC")
                    short_long = (not same_exact) and (
                        sbstc_pair or bool(nna and nnb and (nna in nnb or nnb in nna))
                    )
                gen_vs_named = ga ^ gb
                same_reg = bool((ra and rb and ra == rb) or shared_four)
                same_src = (ba.get("source") or "").strip().lower() == (bb.get("source") or "").strip().lower()

                reason = None
                if ta is not None and tb is not None:
                    diff = abs(ta - tb)
                    if diff == 0 and (same_exact or short_long or gen_vs_named or same_reg):
                        reason = "same_time_dup"
                    elif 0 < diff <= 30 and same_reg and (same_exact or short_long):
                        reason = "near_30m_same_reg"
                    elif 0 < diff <= 10 and (same_exact or short_long) and not same_src and not (
                        ba["id"].startswith(("nbstc-", "sbstc-", "wbtc-"))
                        and bb["id"].startswith(("nbstc-", "sbstc-", "wbtc-"))
                    ):
                        reason = "near_10m_cross_source"
                    elif diff == 720 and (same_exact or short_long or gen_vs_named):
                        # Only drop if the PM side has an AM stop0 OR morning arrival (confirmed AM/PM bug clone!)
                        pm_b = ba if ta >= 720 else bb
                        pm_s0 = parse_time((pm_b.get("stoppages") or [{}])[0].get("up_time", ""))
                        pm_arr = parse_time(pm_b.get("arrival_time", ""))
                        pm_dep = parse_time(pm_b.get("departure_time", ""))
                        if (pm_s0 is not None and pm_s0 < 720) or (
                            pm_arr is not None and pm_arr < pm_dep and pm_arr < 720
                        ):
                            reason = "ampm_clone"
                elif ta is None and tb is None and (same_exact or wbtc_pair or short_long):
                    # Also match WBTC untimed IDs with no clock suffix
                    reason = "untimed_dup"

                if reason:
                    # Keep whichever is NOT the buggy PM-flip clone if diff == 720
                    if reason == "ampm_clone" and ta >= 720 and tb < 720:
                        merge_pair(bb, ba)
                        dropped.add(ia)
                        merges.append((reason, bb["id"], ba["id"]))
                        break
                    else:
                        merge_pair(ba, bb)
                        dropped.add(ib)
                        merges.append((reason, ba["id"], bb["id"]))

    return dropped, merges


def apply_sbstc_redbus_updates(buses, stats):
    """Fix artificial 150m (15m-step) SBSTC durations and add verified redBus Karunamoyee->Bankura trips."""
    existing_keys = {
        (norm_place(b.get("origin")), norm_place(b.get("destination")), (b.get("departure_time") or "").strip().upper())
        for b in buses
        if "sbstc" in (b.get("id", "") + b.get("bus_name", "") + b.get("operator", "")).lower()
    }
    for b in buses:
        bid = b.get("id", "")
        if "sbstc" not in bid:
            continue
        dep, arr = parse_time(b.get("departure_time", "")), parse_time(b.get("arrival_time", ""))
        if dep is None or arr is None:
            continue
        dur = (arr - dep) % 1440
        if dur != 150:
            continue
        no, nd = norm_place(b.get("origin")), norm_place(b.get("destination"))
        if {no, nd} == {"kolkata", "asansol"}:
            new_arr = fmt_time(dep + 265)  # 4h 25m verified against redBus 234 km schedule
            b["arrival_time"] = new_arr
            sts = b.get("stoppages") or []
            if len(sts) >= 3:
                sts[0]["up_time"] = b["departure_time"]
                for st in sts[1:-1]:
                    st["up_time"] = ""
                sts[-1]["up_time"] = new_arr
            stats["sbstc_150m_fixed"] += 1
        elif {no, nd} == {"kolkata", "bankura"}:
            via_arambagh = "arambag" in bid or any("arambag" in (s.get("name") or "").lower() for s in (b.get("stoppages") or []))
            new_arr = fmt_time(dep + (270 if via_arambagh else 300))  # 4h 30m via Arambagh, 5h 00m via Durgapur
            b["arrival_time"] = new_arr
            sts = b.get("stoppages") or []
            if sts and (sts[-1].get("up_time") or "").strip():
                sts[-1]["up_time"] = new_arr
            stats["sbstc_150m_fixed"] += 1

    additions = [
        {
            "id": "sbstc-karunamoyee-bankura-400pm",
            "bus_name": "SBSTC Karunamoyee-Bankura",
            "reg_no": "",
            "operator": "SBSTC",
            "bus_type": "Government - SBSTC",
            "origin": "Karunamoyee",
            "destination": "Bankura",
            "departure_time": "4:00 PM",
            "arrival_time": "9:30 PM",
            "stoppages": [
                {"name": "Karunamoyee", "up_time": "4:00 PM", "down_time": ""},
                {"name": "Dankuni", "up_time": "", "down_time": ""},
                {"name": "Burdwan", "up_time": "", "down_time": ""},
                {"name": "Panagarh", "up_time": "", "down_time": ""},
                {"name": "Durgapur (City Center)", "up_time": "7:45 PM", "down_time": ""},
                {"name": "Barjora", "up_time": "", "down_time": ""},
                {"name": "Beliatore", "up_time": "", "down_time": ""},
                {"name": "Bankura", "up_time": "9:30 PM", "down_time": ""},
            ],
            "source": "redbus.in / sbstc (verified)",
        },
        {
            "id": "sbstc-karunamoyee-bankura-volvo-415pm",
            "bus_name": "SBSTC Karunamoyee-Bankura (Volvo AC)",
            "reg_no": "",
            "operator": "SBSTC",
            "bus_type": "Government - SBSTC (AC)",
            "origin": "Karunamoyee",
            "destination": "Bankura",
            "departure_time": "4:15 PM",
            "arrival_time": "9:30 PM",
            "stoppages": [
                {"name": "Karunamoyee", "up_time": "4:15 PM", "down_time": ""},
                {"name": "Dankuni", "up_time": "", "down_time": ""},
                {"name": "Burdwan", "up_time": "", "down_time": ""},
                {"name": "Panagarh", "up_time": "", "down_time": ""},
                {"name": "Durgapur (City Center)", "up_time": "8:00 PM", "down_time": ""},
                {"name": "Barjora", "up_time": "", "down_time": ""},
                {"name": "Beliatore", "up_time": "", "down_time": ""},
                {"name": "Bankura", "up_time": "9:30 PM", "down_time": ""},
            ],
            "source": "redbus.in / sbstc (verified)",
        },
    ]
    for nb in additions:
        k = (norm_place(nb["origin"]), norm_place(nb["destination"]), nb["departure_time"])
        if k not in existing_keys and not any(x["id"] == nb["id"] for x in buses):
            buses.append(nb)
            existing_keys.add(k)
            stats["sbstc_added"] += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Write changes to JSON files")
    args = ap.parse_args()

    raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buses = raw["buses"]
    stats = defaultdict(int)

    # Phase 0: SBSTC verified updates from redBus official listing
    apply_sbstc_redbus_updates(buses, stats)

    # Phase A: Deduplicate safe confirmed same-corridor duplicates first
    dropped, merges = find_duplicate_drops(buses)
    merges_by_reason = defaultdict(int)
    for r, _, _ in merges:
        merges_by_reason[r] += 1

    kept_buses = [b for i, b in enumerate(buses) if i not in dropped]

    # Phase B: Clean names, internal dup stops, timings
    for b in kept_buses:
        old_n = b.get("bus_name", "")
        new_n = clean_bus_name(old_n)
        if new_n != old_n:
            b["bus_name"] = new_n
            stats["names_cleaned"] += 1

        # Remove duplicate internal stops inside stoppages[] (preserve circular endpoint if same as origin)
        sts = b.get("stoppages") or []
        if len(sts) >= 2:
            seen = set()
            cleaned_sts = []
            is_circ = norm_place(b.get("origin")) == norm_place(b.get("destination")) and norm_place(b.get("origin")) != ""
            for idx, st in enumerate(sts):
                nm = (st.get("name") or "").strip()
                k = nm.lower()
                if not k:
                    continue
                if k in seen:
                    # Keep circular closing stop ONLY if last index on circular route
                    if is_circ and idx == len(sts) - 1 and k == sts[0].get("name", "").strip().lower():
                        cleaned_sts.append(st)
                    else:
                        # Merge missing times into earlier occurrence
                        prev = next(x for x in cleaned_sts if x["name"].strip().lower() == k)
                        if not prev.get("up_time") and st.get("up_time"):
                            prev["up_time"] = st["up_time"]
                        if not prev.get("down_time") and st.get("down_time"):
                            prev["down_time"] = st["down_time"]
                        stats["internal_dup_stops_removed"] += 1
                    continue
                seen.add(k)
                cleaned_sts.append(st)
            if len(cleaned_sts) != len(sts):
                b["stoppages"] = cleaned_sts

        repair_bus_timings(b, stats)

    # Phase C: Fix Ramchandrapur Purulia coord mismatch in stop_coords (swap Kolkata 700150 -> Purulia 723142 in stop_coords, keep Kolkata as homonym!)
    coords = json.loads(COORDS_FILE.read_text(encoding="utf-8"))
    homonyms = json.loads(HOMONYMS_FILE.read_text(encoding="utf-8")) if HOMONYMS_FILE.exists() else {}
    coord_updates = []
    rcp_c = coords.get("Ramchandrapur")
    if rcp_c and rcp_c.get("pin") == "700150":
        old_kol = dict(rcp_c)
        old_kol["addr"] = "Ramchandrapur, Sonarpur, South 24 Parganas, West Bengal"
        coords["Ramchandrapur"] = {
            "lat": 23.57309,
            "lon": 86.80569,
            "confidence": "high",
            "score": 96,
            "source": "arcgis-verified",
            "pin": "723142",
        }
        homonyms["Ramchandrapur"] = [
            {"lat": 23.57309, "lon": 86.80569, "pin": "723142", "addr": "Ramchandrapur, Santuri, Purulia, West Bengal", "source": "arcgis-verified"},
            old_kol,
        ]
        coord_updates.append("Ramchandrapur -> Santuri Purulia (723142) + Kolkata homonym")

    # Add Bishnupur South 24 Pgs homonym (for Amtala / Falta / Diamond Harbour Rd local buses)
    bish_h = homonyms.get("Bishnupur") or []
    if not any("South 24" in (h.get("addr") or "") for h in bish_h):
        homonyms["Bishnupur"] = [
            {"lat": 23.0738, "lon": 87.31991, "pin": "722122", "addr": "Bishnupur, Bankura, West Bengal", "source": "legacy"},
            {"lat": 22.3752, "lon": 88.2768, "pin": "743503", "addr": "Bishnupur, Amtala-Diamond Harbour Rd, South 24 Parganas, West Bengal", "source": "wb-corridor-verified"},
        ]
        coord_updates.append("Added Bishnupur South 24 Parganas (743503) homonym")

    print(f"Original buses: {len(buses)} -> Kept: {len(kept_buses)} (Merged/dropped: {len(dropped)})")
    print("Merges by reason:", dict(merges_by_reason))
    for ex in merges[:15]:
        print("  merge sample:", ex)
    print("Repair stats:", dict(stats))
    print("Coord/Homonym updates:", coord_updates)

    if args.apply:
        raw["buses"] = kept_buses
        DATA_FILE.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        COORDS_FILE.write_text(json.dumps(coords, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        HOMONYMS_FILE.write_text(json.dumps(homonyms, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("APPLIED cleanly.")


if __name__ == "__main__":
    main()
