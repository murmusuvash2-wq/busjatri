#!/usr/bin/env python3
"""Safely merge or enrich unseen busgo.in buses into data/busjatri_data.json.

Enforces:
- Zero duplicate reg_no or (origin, destination, bus_name, ~departure_time) rows.
- When an existing BusJatri bus matches on route+name+dep_time without reg_no,
  enriches missing reg_no/fare instead of inserting a duplicate.
- Strict osm-bus-route-corridor checks: monotonic up_time progression, no
  internal duplicate stop names, valid Bengal bounding box for any new coords,
  and valid 12-hour AM/PM formatting (0 release-gate violations).

Usage:
  python3 scripts/enrich/merge_busgo_new.py [--write]
"""

import json
import math
import os
import re
import sys
import tempfile
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
COORDS_PATH = ROOT / "data" / "stop_coords.json"
TMP_DIR = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
RAW_PATH = TMP_DIR / "busgo_unseen_raw.json"

TIME_12H_RE = re.compile(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", re.I)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-") or "x"


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def norm_reg(s):
    return re.sub(r"[^A-Z0-9]", "", str(s or "").upper())


def norm_place(n):
    n = re.sub(r"\s+", " ", str(n or "").lower()).strip()
    n = re.sub(r"\s*\([^)]*\)", "", n).strip()
    n = re.sub(r"\s+(bus stand|central bus stand|bus terminus|terminus|stand|depot|station|stn|more|mor)$", "", n).strip()
    aliases = {
        "burdwan": "bardhaman",
        "barddhaman": "bardhaman",
        "midnapur": "medinipur",
        "midnapore": "medinipur",
        "baharampur": "berhampore",
        "coochbehar": "cooch behar",
        "krishnagar": "krishnanagar",
        "tarakeswar": "tarkeshwar",
        "tarkeshwar": "tarkeshwar",
        "esplanade": "kolkata",
        "dharmatala": "kolkata",
        "karunamoyee": "kolkata",
    }
    return aliases.get(n, n)


def norm_bname(n):
    n = re.sub(r"[^a-z0-9]+", " ", str(n or "").lower()).strip()
    n = re.sub(r"\b(ac|non ac|volvo|express|superfast|bus|service|travels|paribahan)\b", "", n)
    return re.sub(r"\s+", " ", n).strip()


def parse_min(t):
    m = TIME_12H_RE.match(clean(t))
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).upper()
    if ap == "AM":
        h = 0 if h == 12 else h
    else:
        h = 12 if h == 12 else h + 12
    return h * 60 + mi


def haversine_km(a, b):
    r = 6371.0
    dlat = math.radians(b[0] - a[0])
    dlon = math.radians(b[1] - a[1])
    x = math.sin(dlat / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(dlon / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(x), math.sqrt(1 - x))


def sanitize_stoppages(raw_stops, dep_time):
    out = []
    seen_names = set()
    prev_m = None
    crossed_midnight = False
    for s in raw_stops or []:
        name = clean(s.get("name"))
        if not name or name in ("—", "-"):
            continue
        nk = name.lower()
        if nk in seen_names:
            continue
        seen_names.add(nk)
        ut = clean(s.get("up_time"))
        dt = clean(s.get("down_time"))
        if dt and parse_min(dt) is None:
            dt = ""
        um = parse_min(ut) if ut else None
        if um is not None:
            if prev_m is not None:
                if um < prev_m:
                    # Allow single overnight wraparound (evening >=17:00 -> early morning <=09:00)
                    if not crossed_midnight and prev_m >= 17 * 60 and um <= 9 * 60:
                        crossed_midnight = True
                    else:
                        ut = ""
                        um = None
            if um is not None:
                prev_m = um
        out.append({"no": len(out) + 1, "name": name, "up_time": ut, "down_time": dt})
    if out and dep_time:
        out[0]["up_time"] = dep_time
    return out


def main():
    write = "--write" in sys.argv
    if not RAW_PATH.exists():
        print(f"Missing {RAW_PATH}")
        sys.exit(1)

    candidates = json.loads(RAW_PATH.read_text(encoding="utf-8"))
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    stop_coords = json.loads(COORDS_PATH.read_text(encoding="utf-8")) if COORDS_PATH.exists() else {}

    existing_regs = {norm_reg(b.get("reg_no")) for b in data["buses"] if len(norm_reg(b.get("reg_no"))) >= 6}
    existing_ids = {b["id"] for b in data["buses"]}

    # Index existing buses by (norm_origin, norm_dest) for fuzzy enrich/dedup
    by_od = defaultdict(list)
    for b in data["buses"]:
        by_od[(norm_place(b.get("origin")), norm_place(b.get("destination")))].append(b)

    added = []
    enriched = 0
    skipped_dupe = 0
    skipped_invalid = 0
    new_coords = 0

    for c in candidates:
        orig = clean(c.get("origin"))
        dest = clean(c.get("destination"))
        bname = clean(c.get("bus_name"))
        if "(" in bname and ")" not in bname:
            bname = bname.replace("(", "").strip()
        dep = clean(c.get("departure_time"))
        arr = clean(c.get("arrival_time"))
        reg = norm_reg(c.get("reg_no"))
        dep_m = parse_min(dep)

        if not orig or not dest or orig == dest or not bname or dep_m is None or dep_m == 0:
            skipped_invalid += 1
            continue
        if len(orig) > 60 or len(dest) > 60:
            skipped_invalid += 1
            continue

        if reg and reg in existing_regs:
            skipped_dupe += 1
            continue

        stops = sanitize_stoppages(c.get("stoppages"), dep)
        if len(stops) < 2:
            skipped_invalid += 1
            continue

        # Check arrival consistency
        arr_m = parse_min(arr)
        is_est_arr = False
        if arr_m is None or arr_m == 0:
            # Find last timed stop or mark estimated
            last_timed = next((s["up_time"] for s in reversed(stops) if s.get("up_time")), "")
            if last_timed and parse_min(last_timed) is not None and last_timed != dep:
                arr = last_timed
            else:
                arr = dep
                is_est_arr = True

        # Fuzzy route+name+dep_time dedup / enrich against existing buses
        od_key = (norm_place(orig), norm_place(dest))
        c_bn = norm_bname(bname)
        matched_existing = None
        for eb in by_od.get(od_key, []):
            em = parse_min(eb.get("departure_time"))
            if em is None:
                continue
            diff = abs(em - dep_m)
            diff = min(diff, 1440 - diff)
            e_bn = norm_bname(eb.get("bus_name"))
            same_name = (c_bn and e_bn and (c_bn == e_bn or c_bn in e_bn or e_bn in c_bn))
            same_exact_time_corp = (
                diff <= 5
                and any(k in bname.upper() for k in ("SBSTC", "NBSTC", "WBTC", "CSTC"))
                and any(k in (eb.get("bus_name") or "").upper() or k in (eb.get("operator") or "").upper() for k in ("SBSTC", "NBSTC", "WBTC", "CSTC"))
            )
            if (same_name and diff <= 15) or same_exact_time_corp:
                matched_existing = eb
                break

        if matched_existing:
            did_enrich = False
            if reg and not norm_reg(matched_existing.get("reg_no")):
                matched_existing["reg_no"] = reg
                existing_regs.add(reg)
                did_enrich = True
            if c.get("fare") and not clean(matched_existing.get("fare")):
                matched_existing["fare"] = clean(c["fare"])
                did_enrich = True
            if did_enrich:
                enriched += 1
            else:
                skipped_dupe += 1
            continue

        # Validate coordinates cleanly inside Bengal bounding box before saving
        prev_xy = None
        for s_name, xy in (c.get("coords") or {}).items():
            lat, lon = xy.get("lat"), xy.get("lon")
            if lat is None or lon is None:
                continue
            if not (21.4 <= lat <= 27.3 and 85.5 <= lon <= 90.0):
                continue
            if prev_xy and haversine_km(prev_xy, (lat, lon)) > 55.0:
                continue
            prev_xy = (lat, lon)
            if s_name not in stop_coords and clean(s_name):
                stop_coords[clean(s_name)] = {"lat": round(lat, 6), "lon": round(lon, 6)}
                new_coords += 1

        bid_base = f"busgo-{slug(bname)}-{slug(orig)}-{slug(dest)}"
        bid = bid_base
        ctr = 1
        while bid in existing_ids:
            bid = f"{bid_base}-{ctr}"
            ctr += 1
        existing_ids.add(bid)
        if reg:
            existing_regs.add(reg)

        entry = {
            "id": bid,
            "bus_name": bname,
            "reg_no": reg,
            "operator": clean(c.get("operator")) or "—",
            "bus_type": clean(c.get("bus_type")) or "Private - NON AC",
            "origin": orig,
            "destination": dest,
            "departure_time": dep,
            "arrival_time": arr,
            "contact_number": "Not Available !",
            "depot_name": "",
            "route": f"{orig} - {dest}",
            "stoppages": stops,
            "source": "busgo.in",
            "total_stoppages": len(stops),
            "detail_url": clean(c.get("detail_url")),
        }
        if clean(c.get("fare")):
            entry["fare"] = clean(c["fare"])
        if is_est_arr:
            entry["is_estimated_arrival"] = True

        added.append(entry)
        by_od[od_key].append(entry)

    print(f"Candidates: {len(candidates)} | Added: {len(added)} | Enriched existing: {enriched} | Skipped dupe: {skipped_dupe} | Invalid: {skipped_invalid} | New coords: {new_coords}")

    if not write or (not added and enriched == 0):
        return

    data["buses"].extend(added)

    routes_map = defaultdict(list)
    stops_map = defaultdict(list)
    for b in data["buses"]:
        o, d = clean(b.get("origin")), clean(b.get("destination"))
        if o and d and o != "—" and d != "—":
            routes_map[f"{slug(o)}-to-{slug(d)}"].append(b["id"])
        seen_s = set()
        for s in b.get("stoppages") or []:
            sn = clean(s.get("name") if isinstance(s, dict) else str(s))
            if sn and sn not in seen_s:
                seen_s.add(sn)
                stops_map[sn].append(b["id"])

    routes_out = {}
    for b in data["buses"]:
        o, d = clean(b.get("origin")), clean(b.get("destination"))
        k = f"{slug(o)}-to-{slug(d)}"
        if k in routes_map and k not in routes_out:
            routes_out[k] = {"from": o, "to": d, "bus_ids": list(dict.fromkeys(routes_map[k]))}

    data["routes"] = routes_out
    data["stops"] = {sn: {"name": sn, "bus_ids": list(dict.fromkeys(ids))} for sn, ids in stops_map.items()}
    data["meta"]["total_buses"] = len(data["buses"])
    data["meta"]["total_routes"] = len(routes_out)
    data["meta"]["total_stops"] = len(data["stops"])
    data["meta"]["last_updated"] = str(date.today())

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if new_coords:
        COORDS_PATH.write_text(json.dumps(stop_coords, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE busjatri_data.json ({data['meta']['total_buses']} buses, {data['meta']['total_stops']} stops, {data['meta']['total_routes']} routes)")


if __name__ == "__main__":
    main()
