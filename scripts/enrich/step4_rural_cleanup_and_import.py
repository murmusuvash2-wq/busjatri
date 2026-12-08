#!/usr/bin/env python3
"""Step 4 Rural Bus Data Hygiene Cleanup & Verified Open/Govt Import.

Idempotently:
  1. Transliterates the 6 broken Bengali-script wbbustime.in rows (origin, destination,
     route, and ordered stoppages) to clean standard English names.
  2. Removes exact duplicate record `wbbustime-shyamali-durgapur-station-suri`.
  3. Cleans safe spelling typos/brackets (Rajchandra- pur, kalna, Shilda, Amlashuli,
     Coochbehar, Sapoorji/ee, Nagerbazar, Parnashree, Cooch Behar (AC/Non-AC), etc.)
     without breaking existing `_redirects` canonicals.
  4. Adds missing official WBTC Banglashree (Kolkata -> Siliguri) departures from
     `data/wbtc_official_longdistance.csv` and `NBSTC Siliguri -> Gorubathan`.
  5. Imports curated missing rural/Sundarban/North 24P/Howrah routes with full ordered
     stoppages & stop coordinates from open `arkodeepg/calcutta-transport` CSVs.
"""

import csv
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
META_PATH = ROOT / "data" / "meta.json"
COORDS_PATH = ROOT / "data" / "stop_coords.json"
CT_DIR = Path("/data/user/0/ai.antigem/files/usr/tmp/ct/data/bus")

TODAY = date.today().isoformat()


def nslug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


# Exact transliterations for the 6 broken Bengali-script wbbustime rows
BN_TO_EN = {
    "wbbustime-vinayak--": (
        "Barabazar",
        "Durgapur (Station)",
        ["Barabazar", "Manbazar", "Bankura", "Durgapur", "Hijla", "Sindri", "Chepua", "Pairachali"],
    ),
    "wbbustime-bura-baba--": (
        "Durgapur",
        "Disergarh",
        ["Durgapur", "Asansol", "Raghunathpur", "Bankura", "Raniganj", "Adra", "Kashipur", "Talajuri"],
    ),
    "wbbustime-sahil-travels--": (
        "Dhulian",
        "Barddhaman Nawabhat Bus Stand",
        ["Dhulian", "Jangipur", "Kuli", "Burdwan", "House Nagar", "Basudebpur", "Sazur More", "Chander More"],
    ),
    "wbbustime-nbstc-coochbehar-depot--": (
        "Cooch Behar",
        "Esplanade",
        ["Cooch Behar", "Khagrabari", "Pundibari", "Ghoksadanga", "Falakata", "Moranga", "Dhupguri", "Mainaguri Bypass"],
    ),
    "wbbustime-shankar-parwati--": (
        "Tatanagar",
        "Esplanade",
        ["Tatanagar", "Barabazar", "Manbazar", "Jorda", "Bankura Bypass", "Durgapur", "Kolkata", "Dankuni"],
    ),
    "wbbustime-tanushree-x-x": (
        "Kirnahar",
        "Binodia",
        ["Kirnahar", "Salar", "Kandi", "Daskalgram", "Futisanko", "Kandra", "Komarpur", "Nirol", "Binodia"],
    ),
}

# Safe exact place-name cleanups (do not touch Tarkeshwar/Arambag pairs anchored in _redirects)
SAFE_PLACE_FIXES = {
    "Rajchandra- pur": "Rajchandrapur",
    "kalna": "Kalna",
    "Shilda": "Silda",
    "Amlashuli": "Amlasuli",
    "Coochbehar": "Cooch Behar",
    "Cooch Behar (AC)": "Cooch Behar",
    "Cooch Behar (Non-AC)": "Cooch Behar",
    "Cooch Behar (Non AC)": "Cooch Behar",
    "Kolkata (AC)": "Kolkata",
    "Kolkata (Rocket)": "Kolkata",
    "Kolkata (Drop Points)": "Kolkata",
    "Sapoorji": "Shapoorji",
    "Sapoorjee": "Shapoorji",
    "Shapooji Housing": "Shapoorji",
    "Nagerbazar": "Nager Bazar",
    "Parnashree": "Parnasree",
    "Kakdip": "Kakdwip",
    "Kakdwip Bus Stand": "Kakdwip",
    "Tncbt, Siliguri": "Siliguri (TNCBT)",
    "TNCBT Siliguri": "Siliguri (TNCBT)",
    "Garu Bathan": "Gorubathan",
    # Clean calcutta-transport long terminal names to BusJatri canonical names
    "Esplanade L20 Bus Terminus": "Esplanade",
    "Esplanade L20": "Esplanade",
    "Saltlake Karunamoyee": "Karunamoyee",
    "Baruipur Fultala Central Terminus": "Baruipur",
    "Baruipur Fultala": "Baruipur",
    "Barasat Titumir Bus Stand": "Barasat",
    "Bongaon Motigunge Bus Stand": "Bangaon",
    "Boshirhat boardghat": "Basirhat",
    "Bashirhat (Malancha)": "Basirhat",
    "Bijaygunge bazar (Lakshmikantapur)": "Lakshmikantapur",
    "Howrah Maidan (Amtala Phari)": "Howrah Maidan",
    "Airport Domestic Terminus": "Airport",
    "Dhola bus stop": "Dholahat",
    "Barasat Chapadali": "Barasat (Chapadali)",
    "Techonopolis": "Technopolis",
    "Sector V (Saltlake)": "Salt Lake Sector V",
    "Newtown": "New Town",
    "Ecospace": "Eco Space",
}

TARGET_CT_IDS = {
    "bus_ac14",
    "bus_c26",
    "bus_73_2",
    "bus_78_1_2",
    "bus_81",
    "bus_81_1",
    "bus_235",
    "bus_rt7",
    "bus_rt11a",
    "bus_rt13",
    "bus_rt13a",
    "bus_rt18",
    "bus_m15",
    "bus_sd29",
    "bus_sd33",
    "bus_sd51",
    "bus_sd63",
    "bus_sd64",
    "bus_sd82",
    "bus_sd94",
    "bus_dn5",
    "bus_dn8",
    "bus_dn9_1",
    "bus_dn12",
    "bus_dn12_1",
    "bus_dn13",
    "bus_dn13a",
    "bus_dn16_1",
    "bus_dn17",
    "bus_dn19",
    "bus_dn26",
    "bus_dn28",
    "bus_dn35",
    "bus_dn38",
    "bus_dn43",
    "bus_dn47",
    "bus_mm3",
    "bus_mm6",
    "bus_mm6_1",
    "bus_mm7",
    "bus_mn2",
    "bus_mn3",
    "bus_mn6",
    "bus_sta_amta_airport",
    "bus_sta_amta_newtown",
    "bus_sta_bagnan_ecospace",
    "bus_sta_botanical_garden_dhamakhali",
    "bus_sta_gadiara_rajarhat",
    "bus_sta_kadamtala_newtown",
    "bus_sta_shyampur_kolkata_station",
    "bus_vs6",
    "bus_st27",
    "bus_st28",
    "bus_st29",
    "bus_d2",
    "bus_e66",
}


def clean_place(p):
    p = " ".join(str(p or "").split())
    return SAFE_PLACE_FIXES.get(p, p)


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = d["buses"]
    before_count = len(buses)

    # 1. Drop exact duplicate
    buses = [b for b in buses if b.get("id") != "wbbustime-shyamali-durgapur-station-suri"]
    dropped_dups = before_count - len(buses)

    # 2. Fix 6 Bengali-script rows + apply safe spelling fixes across all rows
    fixed_bn = 0
    fixed_spell = 0
    for b in buses:
        bid = b.get("id")
        if bid in BN_TO_EN:
            orig, dest, stops = BN_TO_EN[bid]
            if b.get("origin") != orig or b.get("destination") != dest:
                b["origin"] = orig
                b["destination"] = dest
                b["route"] = f"{orig} - {dest}"
                b["stoppages"] = [
                    {"no": i + 1, "name": st, "up_time": "", "down_time": ""}
                    for i, st in enumerate(stops)
                ]
                b["total_stoppages"] = len(stops)
                fixed_bn += 1

        o2 = clean_place(b.get("origin"))
        d2 = clean_place(b.get("destination"))
        if o2 != b.get("origin") or d2 != b.get("destination"):
            b["origin"] = o2
            b["destination"] = d2
            b["route"] = f"{o2} - {d2}"
            fixed_spell += 1

    existing_ids = {b.get("id") for b in buses}
    existing_od_times = {
        (nslug(b.get("origin")), nslug(b.get("destination")), (b.get("departure_time") or "").strip().lower())
        for b in buses
    }
    existing_od = {(nslug(b.get("origin")), nslug(b.get("destination"))) for b in buses}

    added_official = 0
    # 3. Missing official WBTC Kolkata (Esplanade) -> Siliguri Banglashree Volvo AC departures
    wb_ld_path = ROOT / "data" / "wbtc_official_longdistance.csv"
    if wb_ld_path.exists():
        for row in csv.DictReader(wb_ld_path.open(encoding="utf-8")):
            if row.get("Origin", "").strip() == "Kolkata (Esplanade)" and row.get("Destination", "").strip() == "Siliguri":
                via_raw = [s.strip() for s in (row.get("Exhaustive_Via_Stoppages_List") or "").split(",") if s.strip()]
                stops = [{"no": i + 1, "name": s, "up_time": "", "down_time": ""} for i, s in enumerate(via_raw)]
                for t_raw in (row.get("Departure_Times") or "").split(","):
                    t_clean = re.sub(r"\s*\([^)]*\)", "", t_raw).strip()
                    t_clean = re.sub(r"^0(\d:)", r"\1", t_clean)
                    if not t_clean:
                        continue
                    bid = f"wbtc-banglashree-kolkata-siliguri-{nslug(t_clean)}"
                    if bid in existing_ids or ("kolkata", "siliguri", t_clean.lower()) in existing_od_times:
                        continue
                    buses.append(
                        {
                            "id": bid,
                            "bus_name": "WBTC Banglashree Volvo AC",
                            "reg_no": "GOVT-WBTC",
                            "operator": "WBTC",
                            "bus_type": "Government - AC Volvo",
                            "origin": "Kolkata (Esplanade)",
                            "destination": "Siliguri",
                            "departure_time": t_clean,
                            "arrival_time": "",
                            "contact_number": "",
                            "depot_name": "Esplanade",
                            "route": "Kolkata (Esplanade) - Siliguri",
                            "stoppages": stops,
                            "source": "WBTC official route list",
                            "total_stoppages": len(stops),
                            "detail_url": "",
                        }
                    )
                    existing_ids.add(bid)
                    existing_od_times.add(("kolkata", "siliguri", t_clean.lower()))
                    existing_od.add(("kolkata", "siliguri"))
                    existing_od.add(("kolkata-esplanade", "siliguri"))
                    added_official += 1

    # Missing NBSTC Siliguri -> Gorubathan
    if ("siliguri", "gorubathan") not in existing_od:
        bid = "nbstc-official-siliguri-gorubathan"
        if bid not in existing_ids:
            buses.append(
                {
                    "id": bid,
                    "bus_name": "NBSTC",
                    "reg_no": "GOVT-NBSTC",
                    "operator": "NBSTC",
                    "bus_type": "Government - NON AC",
                    "origin": "Siliguri",
                    "destination": "Gorubathan",
                    "departure_time": "",
                    "arrival_time": "",
                    "contact_number": "",
                    "depot_name": "Siliguri",
                    "route": "Siliguri - Gorubathan",
                    "stoppages": [
                        {"no": 1, "name": "Siliguri", "up_time": "", "down_time": ""},
                        {"no": 2, "name": "Sevoke", "up_time": "", "down_time": ""},
                        {"no": 3, "name": "Damdim", "up_time": "", "down_time": ""},
                        {"no": 4, "name": "Gorubathan", "up_time": "", "down_time": ""},
                    ],
                    "source": "NBSTC official (Cooch Behar) PDF",
                    "total_stoppages": 4,
                    "detail_url": "",
                }
            )
            existing_ids.add(bid)
            existing_od.add(("siliguri", "gorubathan"))
            added_official += 1

    # 4. Import curated rural/Sundarban/North 24P/Howrah routes from calcutta-transport
    added_ct = 0
    coords_added = 0
    if CT_DIR.exists():
        ct_routes = list(csv.DictReader((CT_DIR / "routes.csv").open(encoding="utf-8")))
        ct_stops = {r["stop_id"]: r for r in csv.DictReader((CT_DIR / "stops.csv").open(encoding="utf-8"))}
        ct_r_stops = defaultdict(list)
        for r in csv.DictReader((CT_DIR / "route_stops.csv").open(encoding="utf-8")):
            ct_r_stops[(r["route_id"], r.get("direction", "0"))].append(
                (int(r.get("stop_sequence") or 0), r["stop_id"])
            )

        coords = json.loads(COORDS_PATH.read_text(encoding="utf-8")) if COORDS_PATH.exists() else {}

        for r in ct_routes:
            rid = r["route_id"]
            if rid not in TARGET_CT_IDS:
                continue
            bid = f"ct-{rid}"
            orig = clean_place(r.get("origin"))
            dest = clean_place(r.get("destination"))
            if not orig or not dest:
                continue
            if bid in existing_ids or (nslug(orig), nslug(dest)) in existing_od:
                continue

            rn = (r.get("route_name") or "").strip() or f"{orig} - {dest}"
            op_raw = (r.get("operator") or "").strip()
            is_gov = op_raw.upper() in ("WBTC", "CSTC", "SBSTC", "NBSTC")
            op_name = op_raw.upper() if is_gov else "Private"
            is_ac = rn.upper().startswith(("AC", "VS", "V-", "ST-"))
            bus_type = (
                f"{'Government' if is_gov else 'Private'} - {'AC' if is_ac else 'NON AC'}"
            )

            seq_raw = sorted(ct_r_stops.get((rid, "0"), []))
            stops = []
            seen_s = set()
            for _, sid in seq_raw:
                st_info = ct_stops.get(sid)
                if not st_info:
                    continue
                st_name = clean_place(st_info.get("stop_name"))
                if not st_name or st_name in seen_s:
                    continue
                seen_s.add(st_name)
                stops.append({"no": len(stops) + 1, "name": st_name, "up_time": "", "down_time": ""})
                lat, lon = st_info.get("lat"), st_info.get("lon")
                if lat and lon and st_name not in coords:
                    try:
                        coords[st_name] = [round(float(lat), 5), round(float(lon), 5)]
                        coords_added += 1
                    except ValueError:
                        pass

            if len(stops) < 2:
                stops = [
                    {"no": 1, "name": orig, "up_time": "", "down_time": ""},
                    {"no": 2, "name": dest, "up_time": "", "down_time": ""},
                ]
            dep_t = (r.get("first_service") or "").strip()
            buses.append(
                {
                    "id": bid,
                    "bus_name": rn,
                    "reg_no": "GOVT" if is_gov else "",
                    "operator": op_name,
                    "bus_type": bus_type,
                    "origin": orig,
                    "destination": dest,
                    "departure_time": dep_t,
                    "arrival_time": (r.get("last_service") or "").strip(),
                    "contact_number": "",
                    "depot_name": orig,
                    "route": f"{orig} - {dest}",
                    "stoppages": stops,
                    "source": "calcutta-transport (Open GTFS/CSV)",
                    "total_stoppages": len(stops),
                    "detail_url": "",
                }
            )
            existing_ids.add(bid)
            existing_od.add((nslug(orig), nslug(dest)))
            added_ct += 1

        if coords_added:
            COORDS_PATH.write_text(json.dumps(coords, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5. Update metadata & write data files cleanly
    unique_routes = {(nslug(b.get("origin")), nslug(b.get("destination"))) for b in buses if b.get("origin") and b.get("destination")}
    unique_stops = set()
    for b in buses:
        if b.get("origin"):
            unique_stops.add(nslug(b["origin"]))
        if b.get("destination"):
            unique_stops.add(nslug(b["destination"]))
        for s in (b.get("stoppages") or []):
            nm = s.get("name") if isinstance(s, dict) else s
            if nm:
                unique_stops.add(nslug(nm))

    d["buses"] = buses
    d.setdefault("meta", {})
    d["meta"]["total_buses"] = len(buses)
    d["meta"]["total_routes"] = len(unique_routes)
    d["meta"]["total_stops"] = len(unique_stops)
    d["meta"]["last_updated"] = TODAY
    DATA_PATH.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

    if META_PATH.exists():
        meta = json.loads(META_PATH.read_text(encoding="utf-8"))
        meta["total_buses"] = len(buses)
        meta["total_routes"] = len(unique_routes)
        meta["total_stops"] = len(unique_stops)
        meta["last_updated"] = TODAY
        if "calcutta-transport (GitHub)" not in meta.get("sources", []):
            meta.setdefault("sources", []).append("calcutta-transport (GitHub)")
        META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    print(
        f"step4_rural: before={before_count} -> after={len(buses)} | dropped_dups={dropped_dups} "
        f"| fixed_bn={fixed_bn} | fixed_spell={fixed_spell} | added_official={added_official} "
        f"| added_ct={added_ct} | coords_added={coords_added} | routes={len(unique_routes)} | stops={len(unique_stops)}"
    )


if __name__ == "__main__":
    main()
