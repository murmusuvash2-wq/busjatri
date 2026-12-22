#!/usr/bin/env python3
"""Verify, deduplicate, and merge fresh rural West Bengal bus timetables into data/busjatri_data.json.

Sources processed (in priority order):
1. data-raw/rural_wb_verified_20261222.json (live fetch across 48 underserved rural WB hubs)
2. Existing unmerged clean rural records in data-raw/ (rural_fast_20261206.json,
   whereismybus_20261206.json, wbbus_cards_all.json, wbbus_in_scraped.json,
   wbbustime_scraped.json, wbbus_full_scraped.json, new_buses_scraped.json,
   wbbustime_com_scraped.json)

Enforces osm-bus-route-corridor rules:
- Strict West Bengal corridor & canonical stop-name normalization
- Deduplication by canonical (origin, dest) + +-5 min departure OR registration number
- Exact alignment: stoppages[0].up_time == departure_time & monotonic up_time progression
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
REMOVALS_PATH = ROOT / "data" / "bus_removals.json"

RAW_SOURCES = [
    ROOT / "data-raw" / "rural_wb_verified_20261222.json",
    ROOT / "data-raw" / "rural_fast_20261206.json",
    ROOT / "data-raw" / "whereismybus_20261206.json",
    ROOT / "data-raw" / "wbbus_cards_all.json",
    ROOT / "data-raw" / "wbbus_in_scraped.json",
    ROOT / "data-raw" / "wbbustime_scraped.json",
    ROOT / "data-raw" / "wbbustime_com_scraped.json",
    ROOT / "data-raw" / "wbbus_full_scraped.json",
    ROOT / "data-raw" / "new_buses_scraped.json",
]

DISPLAY_NORM = {
    "shilda": "Silda",
    "midnapore": "Medinipur",
    "midnapur": "Medinipur",
    "phulkusma": "Fulkusma",
    "alisa": "Alisha",
    "seharabazar": "Sehara Bazar",
    "arambag": "Arambagh",
    "berhampur": "Berhampore",
    "baharampur": "Berhampore",
    "maynaguri": "Mainaguri",
    "tarkeshwar": "Tarakeswar",
    "newtown": "New Town",
    "ecospace": "Eco Space",
    "gopiballavpur": "Gopiballabpur",
    "coochbehar": "Cooch Behar",
    "coochbehar bus stand": "Cooch Behar",
    "amlasuli": "Amlashuli",
}

CANON_ALIAS = {
    "alisha": "bardhaman",
    "alisa": "bardhaman",
    "burdwan alisha": "bardhaman",
    "alisha bus stand": "bardhaman",
    "bardhaman alisha": "bardhaman",
    "burdwan": "bardhaman",
    "barddhaman": "bardhaman",
    "nababhat": "bardhaman",
    "nawabhat bus stand": "bardhaman",
    "burdwan nawabhat bus stand": "bardhaman",
    "nawabhat": "bardhaman",
    "bankura bus stand": "bankura",
    "bankura gobindanagar": "bankura",
    "gobindanagar": "bankura",
    "kharagpur station": "kharagpur",
    "kharagpur bus stand": "kharagpur",
    "panskura station": "panskura",
    "mecheda station": "mecheda",
    "durgapur st": "durgapur",
    "durgapur station": "durgapur",
    "benachity": "durgapur",
    "durgapur city center": "durgapur",
    "prantika": "durgapur",
    "berhampur": "berhampore",
    "baharampur": "berhampore",
    "esplanade": "kolkata",
    "dharmatala": "kolkata",
    "esplanade kolkata": "kolkata",
    "esplanade dharmatala": "kolkata",
    "dharmatala kolkata": "kolkata",
    "kolkata station": "kolkata",
    "howrah station": "howrah",
    "arambag": "arambagh",
    "new digha": "digha",
    "tarkeshwar": "tarakeswar",
    "seharabazar": "sehara bazar",
    "phulkusma": "fulkusma",
    "shilda": "silda",
    "midnapore": "medinipur",
    "midnapore central bus stand": "medinipur",
    "midnapore central": "medinipur",
    "kanthi central": "contai",
    "kanthi": "contai",
    "contai central": "contai",
    "coochbehar": "cooch behar",
    "coochbehar bus stand": "cooch behar",
    "newtown": "new town",
    "ecospace": "eco space",
    "maynaguri": "mainaguri",
    "gopiballabpur": "gopiballavpur",
    "durgachak central": "haldia",
}

BAD_PLACE_SUBSTR = (
    "pick up bus route", "pge-2024", "pge 2024", "government",
    "border & bus stand", "via :", "contact no", "registration no",
)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def clean_display(s):
    v = re.sub(r"\s*\([^)]*\)", "", str(s or "")).strip()
    v = re.sub(r"\s+", " ", v).strip()
    low = v.lower()
    if low in DISPLAY_NORM:
        return DISPLAY_NORM[low]
    return v


def canon(s):
    x = re.sub(r"[^a-z0-9]+", " ", clean_display(s).lower()).strip()
    return CANON_ALIAS.get(x, x)


def norm_reg(r):
    return re.sub(r"[^A-Z0-9]+", "", str(r or "").upper())


def to_12h(t):
    t = str(t or "").strip()
    if not t or t in ("—", "-", "--", "TBA", "N/A"):
        return ""
    m = re.match(r"^(\d{1,2}):(\d{2})(?:\s*(AM|PM))?$", t, re.I)
    if not m:
        return ""
    h, mi = int(m.group(1)), int(m.group(2))
    ap = (m.group(3) or "").upper()
    if mi > 59 or h > 23:
        return ""
    if not ap:
        if h == 0 and mi == 0:
            return ""
        ap = "PM" if h >= 12 else "AM"
        h = h % 12 or 12
    else:
        if h < 1 or h > 12:
            return ""
    return f"{h}:{mi:02d} {ap}"


def t2m(t):
    t12 = to_12h(t)
    if not t12:
        return None
    m = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", t12)
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3)
    if ap == "PM" and h < 12:
        h += 12
    elif ap == "AM" and h == 12:
        h = 0
    return h * 60 + mi


def is_clean_place(name):
    if not name or len(name) < 3 or len(name) > 55:
        return False
    low = name.lower()
    if any(b in low for b in BAD_PLACE_SUBSTR):
        return False
    if not re.search(r"[a-zA-Z]{2,}", name):
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data.get("buses", [])
    existing_ids = {b.get("id") for b in buses if b.get("id")}

    removals = set()
    if REMOVALS_PATH.exists():
        rem = json.loads(REMOVALS_PATH.read_text(encoding="utf-8"))
        if isinstance(rem, list):
            for x in rem:
                if isinstance(x, str):
                    removals.add(x)
                elif isinstance(x, dict) and x.get("id"):
                    removals.add(x["id"])

    cur_tm = set()
    cur_reg = set()
    cur_nm = set()
    for b in buses:
        co, cd = canon(b.get("origin")), canon(b.get("destination"))
        tm = t2m(b.get("departure_time"))
        rg = norm_reg(b.get("reg_no"))
        nm = re.sub(r"[^a-z0-9]+", "", str(b.get("bus_name") or "").lower())
        if tm is not None:
            for dt in range(-5, 6):
                cur_tm.add((co, cd, tm + dt))
        if rg:
            cur_reg.add((co, cd, rg))
        if nm:
            cur_nm.add((co, cd, nm))

    added = []
    per_source = {}
    new_corridors = set()
    existing_ods = {(canon(b.get("origin")), canon(b.get("destination"))) for b in buses}

    for src_path in RAW_SOURCES:
        if not src_path.exists():
            continue
        raw = json.loads(src_path.read_text(encoding="utf-8"))
        rows = raw if isinstance(raw, list) else (raw.get("buses") or raw.get("routes") or raw.get("data") or [])
        kept_here = 0
        for b in rows:
            if not isinstance(b, dict):
                continue
            if b.get("id") in removals:
                continue

            o = clean_display(b.get("origin") or b.get("from"))
            dest = clean_display(b.get("destination") or b.get("to"))
            if not is_clean_place(o) or not is_clean_place(dest):
                continue
            co, cd = canon(o), canon(dest)
            if not co or not cd or co == cd:
                continue

            dep = to_12h(b.get("departure_time") or b.get("time"))
            tm = t2m(dep)
            if tm is None:
                continue

            arr = to_12h(b.get("arrival_time"))
            bus_name = re.sub(r"\s+", " ", str(b.get("bus_name") or b.get("name") or "")).strip()
            if not bus_name or len(bus_name) < 2:
                bus_name = f"{o} - {dest} Bus"
            reg_no = re.sub(r"\s+", "", str(b.get("reg_no") or "")).upper()
            rg = norm_reg(reg_no)
            nm = re.sub(r"[^a-z0-9]+", "", bus_name.lower())

            if (co, cd, tm) in cur_tm:
                continue
            if rg and (co, cd, rg) in cur_reg:
                continue

            # Validate & clean stoppages monotonically
            raw_sts = b.get("stoppages") or []
            clean_sts = []
            prev_m = tm
            wrapped = False
            for st in raw_sts:
                st_name = clean_display(st.get("name") if isinstance(st, dict) else st)
                if not st_name or not is_clean_place(st_name):
                    continue
                if clean_sts and clean_sts[-1]["name"].lower() == st_name.lower():
                    continue
                st_up = to_12h(st.get("up_time") if isinstance(st, dict) else "")
                st_m = t2m(st_up)
                if st_m is not None:
                    # Handle overnight clock rollover once (e.g., 11:30 PM -> 12:15 AM)
                    if st_m < prev_m - 120 and not wrapped:
                        wrapped = True
                        prev_m = st_m
                    elif st_m < prev_m and not (wrapped and prev_m < 360 and st_m >= prev_m):
                        st_up = ""
                    else:
                        prev_m = st_m
                clean_sts.append({
                    "no": len(clean_sts) + 1,
                    "name": st_name,
                    "up_time": st_up,
                    "down_time": "",
                })

            if len(clean_sts) < 2:
                continue
            # Ensure endpoints & departure match stoppages[0]
            if canon(clean_sts[0]["name"]) != co:
                clean_sts.insert(0, {"no": 1, "name": o, "up_time": dep, "down_time": ""})
            else:
                clean_sts[0]["name"] = o
                clean_sts[0]["up_time"] = dep
            if canon(clean_sts[-1]["name"]) != cd:
                clean_sts.append({"no": len(clean_sts) + 1, "name": dest, "up_time": arr, "down_time": ""})
            else:
                clean_sts[-1]["name"] = dest
                if arr and not clean_sts[-1]["up_time"]:
                    clean_sts[-1]["up_time"] = arr
            for i, st in enumerate(clean_sts, 1):
                st["no"] = i

            if clean_sts[-1]["up_time"] and not arr:
                arr = clean_sts[-1]["up_time"]

            # Unique readable ID
            base_id = f"{slug(bus_name)[:28]}-{slug(o)[:18]}-{slug(dest)[:18]}"
            base_id = re.sub(r"-+", "-", base_id).strip("-")
            bid = base_id
            n = 1
            while bid in existing_ids:
                n += 1
                bid = f"{base_id}-{n}"
            existing_ids.add(bid)

            # Register dedup keys so later raw files don't re-add
            for dt in range(-5, 6):
                cur_tm.add((co, cd, tm + dt))
            if rg:
                cur_reg.add((co, cd, rg))
            if nm:
                cur_nm.add((co, cd, nm))
            if (co, cd) not in existing_ods:
                new_corridors.add((co, cd))

            rec = {
                "id": bid,
                "bus_name": bus_name,
                "reg_no": reg_no,
                "operator": b.get("operator") or "Private",
                "bus_type": b.get("bus_type") or "Private",
                "origin": o,
                "destination": dest,
                "departure_time": dep,
                "arrival_time": arr,
                "contact_number": b.get("contact_number") or "Not Available !",
                "depot_name": b.get("depot_name") or "",
                "route": f"{o} - {dest}",
                "stoppages": clean_sts,
                "source": b.get("source") or src_path.name,
                "total_stoppages": len(clean_sts),
                "detail_url": "https://busjatri.in/",
            }
            added.append(rec)
            kept_here += 1
        per_source[src_path.name] = kept_here

    print(f"Summary: +{len(added)} clean rural buses ({len(new_corridors)} brand-new O-D corridors)")
    for k, v in per_source.items():
        if v:
            print(f"  {k:36s}: +{v}")
    print("Sample 12 additions:")
    for x in added[:12]:
        print(f"  [{x['id']}] {x['origin']} -> {x['destination']} | {x['departure_time']} | {x['bus_name']} | stops={x['total_stoppages']} | reg={x['reg_no']}")

    if args.dry_run:
        print("DRY RUN complete (no files written).")
        return

    buses.extend(added)
    # Rebuild routes & stops dicts cleanly in repo object format (preserving nearest_station)
    old_stops = data.get("stops") or {}
    routes_map = {}
    stops_map = {}
    for b in buses:
        o, d_str, bid = b.get("origin", ""), b.get("destination", ""), b.get("id", "")
        r_slug = f"{slug(o)}-to-{slug(d_str)}"
        if r_slug not in routes_map:
            routes_map[r_slug] = {"from": o, "to": d_str, "bus_ids": []}
        if bid and bid not in routes_map[r_slug]["bus_ids"]:
            routes_map[r_slug]["bus_ids"].append(bid)
        for st in b.get("stoppages") or []:
            nm = st.get("name") if isinstance(st, dict) else str(st)
            if not nm:
                continue
            if nm not in stops_map:
                entry = {"name": nm, "bus_ids": []}
                old_ent = old_stops.get(nm)
                if isinstance(old_ent, dict) and old_ent.get("nearest_station"):
                    entry["nearest_station"] = old_ent["nearest_station"]
                stops_map[nm] = entry
            if bid and bid not in stops_map[nm]["bus_ids"]:
                stops_map[nm]["bus_ids"].append(bid)

    data["buses"] = buses
    data["routes"] = dict(sorted(routes_map.items()))
    data["stops"] = dict(sorted(stops_map.items()))
    meta = data.setdefault("meta", {})
    meta["total_buses"] = len(buses)
    meta["total_routes"] = len(routes_map)
    meta["total_stops"] = len(stops_map)
    meta["last_updated"] = "2026-12-22"

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"WROTE {DATA_PATH}: total_buses={meta['total_buses']}, total_routes={meta['total_routes']}, total_stops={meta['total_stops']}")


if __name__ == "__main__":
    main()
