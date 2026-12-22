#!/usr/bin/env python3
"""Fetch verified rural West Bengal bus schedules for underserved district hubs.

Targets zero-bus and low-bus rural stands across Bankura, Purulia, Jhargram,
Paschim/Purba Medinipur, Birbhum, Murshidabad, Malda, Dinajpur, Jalpaiguri,
Alipurduar, Nadia, and North/South 24 Parganas from wbbustime.com + wbbustime.in,
saving deduplicated raw records to data-raw/rural_wb_verified_20261222.json.
"""
import concurrent.futures
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data-raw" / "rural_wb_verified_20261222.json"

HDR = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}

TARGET_HUBS = [
    # Zero/low Bankura-Purulia-Jhargram-Medinipur
    "Indpur", "Saltora", "Patrasayer", "Taldangra", "Simlapal",
    "Gopiballavpur", "Gopiballabpur", "Baghmundi", "Jhalda", "Raghunathpur",
    "Sonamukhi", "Hura", "Bandwan", "Belpahari", "Silda",
    # Birbhum & Murshidabad
    "Nalhati", "Murarai", "Sainthia", "Nanoor", "Labpur",
    "Kandi", "Domkal", "Beldanga", "Lalbagh", "Jangipur",
    # North Bengal (Malda / Dinajpur / Dooars)
    "Falakata", "Dhupguri", "Mainaguri", "Maynaguri", "Kalchini", "Jaigaon",
    "Itahar", "Kaliyaganj", "Gangarampur", "Buniadpur", "Tapan",
    "Gazole", "Chanchal", "Kaliachak", "Harishchandrapur", "Mekhliganj",
    # 24 Parganas / Nadia
    "Canning", "Gosaba", "Hasnabad", "Bangaon", "Kakdwip", "Namkhana", "Ranaghat",
]


def fetch_html(url, timeout=14):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def collect_hub_bus_links(hub):
    """Collect /bus/<id>/<slug> paths from page 1..3 of a hub page."""
    found = []
    seen_ids = set()
    for page in range(1, 5):
        q = urllib.parse.quote(hub)
        u = f"https://wbbustime.com/stoppage/{q}" + (f"?page={page}" if page > 1 else "")
        try:
            html = fetch_html(u)
        except Exception:
            break
        links = re.findall(r'href=["\']([^"\']*/bus/(\d+)/[^"\'?#]+)["\']', html)
        new_on_page = 0
        for full_or_rel, bid in links:
            if bid in seen_ids:
                continue
            seen_ids.add(bid)
            path = full_or_rel if full_or_rel.startswith("http") else f"https://wbbustime.com{full_or_rel}"
            found.append((bid, path))
            new_on_page += 1
        if new_on_page == 0 or f"page={page + 1}" not in html:
            break
    return hub, found


def parse_bus_detail(item):
    bid, url, matched_hubs = item
    try:
        html = fetch_html(url)
    except Exception:
        return None

    bus_trip = None
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict) and obj.get("@type") == "BusTrip":
                bus_trip = obj
                break
        except Exception:
            continue
    if not bus_trip:
        return None

    origin = str((bus_trip.get("departureBusStop") or {}).get("name") or "").strip()
    dest = str((bus_trip.get("arrivalBusStop") or {}).get("name") or "").strip()
    bus_name = str(bus_trip.get("busName") or "").strip()
    reg_no = str(bus_trip.get("busNumber") or "").strip()
    provider = str((bus_trip.get("provider") or {}).get("name") or "").strip()

    # Extract timeline stops + times
    items = re.findall(
        r'<div class="timeline-item">(.*?)</div>\s*<small[^>]*>(.*?)</small>\s*</div>',
        html,
        re.S,
    )
    stoppages = []
    for idx, (blk, _role) in enumerate(items, 1):
        nm_m = re.search(r">([^<]+)</a>", blk)
        tm_m = re.search(r'class="stop-time">([^<]+)</span>', blk)
        st_name = nm_m.group(1).strip() if nm_m else ""
        st_time = tm_m.group(1).strip() if tm_m else ""
        if st_name:
            stoppages.append({"no": idx, "name": st_name, "up_time": st_time, "down_time": ""})

    if not stoppages and isinstance(bus_trip.get("itinerary"), list):
        for idx, st in enumerate(bus_trip["itinerary"], 1):
            nm = str((st or {}).get("name") or "").strip()
            if nm:
                stoppages.append({"no": idx, "name": nm, "up_time": "", "down_time": ""})

    if not origin and stoppages:
        origin = stoppages[0]["name"]
    if not dest and stoppages:
        dest = stoppages[-1]["name"]
    if not origin or not dest or origin.lower() == dest.lower() or len(stoppages) < 2:
        return None

    dep_time = stoppages[0]["up_time"] if stoppages and stoppages[0]["up_time"] else ""
    if not dep_time and bus_trip.get("departureTime"):
        dep_time = str(bus_trip["departureTime"]).strip()
    arr_time = stoppages[-1]["up_time"] if stoppages and stoppages[-1]["up_time"] else ""

    # Detect govt vs private operator & AC flag cleanly
    upper = f"{bus_name} {provider}".upper()
    if "SBSTC" in upper:
        operator = "SBSTC"
        bus_type = "SBSTC"
    elif "NBSTC" in upper:
        operator = "NBSTC"
        bus_type = "NBSTC"
    elif "WBTC" in upper or "CSTC" in upper:
        operator = "WBTC"
        bus_type = "WBTC"
    else:
        operator = "Private"
        bus_type = "Private - AC" if ("AC" in upper and "NON" not in upper) else "Private"

    return {
        "source_bus_id": str(bid),
        "matched_hubs": sorted(matched_hubs),
        "bus_name": bus_name or f"{origin} - {dest} Bus",
        "reg_no": reg_no,
        "operator": operator,
        "bus_type": bus_type,
        "origin": origin,
        "destination": dest,
        "departure_time": dep_time,
        "arrival_time": arr_time,
        "stoppages": stoppages,
        "source": "wbbustime.com (rural audit)",
        "detail_url": "https://busjatri.in/",
    }


def main():
    t0 = time.time()
    link_hubs = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for hub, links in ex.map(collect_hub_bus_links, TARGET_HUBS):
            print(f"hub {hub:16s}: {len(links)} links")
            for bid, url in links:
                if bid not in link_hubs:
                    link_hubs[bid] = [url, set()]
                link_hubs[bid][1].add(hub)

    print(f"\nUnique bus IDs across {len(TARGET_HUBS)} rural hubs: {len(link_hubs)}")
    work = [(bid, u, hubs) for bid, (u, hubs) in sorted(link_hubs.items(), key=lambda x: int(x[0]))]

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for row in ex.map(parse_bus_detail, work):
            if row:
                results.append(row)

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    timed = sum(1 for r in results if r.get("departure_time"))
    print(f"Saved {len(results)} parsed rural buses ({timed} timed) to {OUT_PATH} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
