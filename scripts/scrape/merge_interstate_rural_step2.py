#!/usr/bin/env python3
"""Merge strictly deduplicated, verified Interstate and Rural WB buses
from data-raw/busgo_noncity_20261231.json into data/busjatri_data.json
and add coordinates for any new stops into data/stop_coords.json.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
COORDS_PATH = ROOT / "data" / "stop_coords.json"
SRC_PATH = ROOT / "data-raw" / "busgo_noncity_20261231.json"

SKIP_URLS = {
    # Contains wrong "Bankura" stop typo between Sagrai and Telipukur; 5:40 AM already exists
    "https://busgo.in/bus/maa-bhawani-kharagpur-barddhaman-priv150112-1997",
}

PLACE_CLEAN = {
    "karunamoyee, saltlake, kolkata": "Karunamoyee",
    "siliguri (tenzing norgay)": "Siliguri (TNCBT)",
    "siliguri junction bus stand": "Siliguri Junction",
    "durgapur city center": "Durgapur (City Center)",
    "cooch behar nbstc terminal": "Cooch Behar",
    "tufanganj kalibari bus stand": "Tufanganj",
    "joygaon": "Jaigaon",
    "barddhaman alisha bus stand": "Bardhaman (Alisha)",
    "bardhaman nababhat bus stand": "Bardhaman (Nababhat)",
    "nababhat bus stand(bardhaman)": "Nababhat",
    "kolkata (dharmatala l20)": "Kolkata (Esplanade)",
    "delhi kashmiri gate isbt": "Delhi",
    "mayapur isckon": "Mayapur",
    "puri masir bari bus stand": "Puri",
}


def clean_place_name(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    low = s.lower()
    return PLACE_CLEAN.get(low, s)


def ultra_p(s):
    s = re.sub(r"\([^)]*\)|Map$", "", str(s or ""), flags=re.I).lower()
    s = re.sub(r",?\s*saltlake,?\s*kolkata", "", s)
    s = re.sub(
        r"\b(nbstc|sbstc|wbtc|bus\s*stand|central|terminus|terminal|stand|depot|bypass|road|kalibari|city\s*cent(?:er|re)|station|junction|tncbt|mallaguri|alisha|nababhat|border|iskcon|masir\s*bari|kashmiri\s*gate\s*isbt|court\s*more)\b",
        "",
        s,
    )
    s = re.sub(r"^(?:new\s*/\s*old|old|new)\s+", "", s.strip())
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    rep = {
        "bardhaman": "burdwan",
        "barddhaman": "burdwan",
        "burdwan": "burdwan",
        "baharampur": "berhampore",
        "berhampore": "berhampore",
        "esplanade": "kolkata",
        "dharmatala": "kolkata",
        "babughat": "kolkata",
        "kolkata": "kolkata",
        "shilda": "silda",
        "tarkeshwar": "tarakeswar",
        "bandowan": "bandwan",
        "arambag": "arambagh",
        "medinipur": "midnapore",
        "midnapur": "midnapore",
        "coochbehar": "cooch behar",
        "kochbihar": "cooch behar",
        "krishnanagar": "krishnagar",
        "dumdum": "dum dum",
        "omarpur": "umarpur",
        "buniyadpur": "buniadpur",
    }
    for k, v in rep.items():
        if s == k or s.startswith(k + " "):
            s = v
            break
    return s


def norm_t(t):
    return re.sub(r"\s+", "", str(t or "").lower())


def clean_reg(s):
    r = re.sub(r"[^A-Z0-9-]", "", str(s or "").upper())
    alnum = r.replace("-", "")
    if len(alnum) < 5 or any(alnum.startswith(p) for p in ("GOVTB", "SBSTC", "NBSTC", "WBTC", "PRIV", "PBG", "MINI", "PAYEL", "SHYAMOLI")):
        return ""
    if "#" in r or "UNKNOW" in r:
        return ""
    return r


def clean_bus_name(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    if s.startswith("(") and ")" not in s:
        s = s.lstrip("(").strip()
    if s.endswith(")") and "(" not in s:
        s = s.rstrip(")").strip()
    return s


def clean_op_and_phone(op, fallback_phone):
    op = re.sub(r"\s+", " ", str(op or "")).strip()
    phone = fallback_phone
    m = re.search(r"\bContact\s+([+\d]{8,14})", op, re.I)
    if m:
        phone = m.group(1)
        op = op[:m.start()].strip()
    op = re.sub(r"\bAltern\w*.*$", "", op, flags=re.I).strip()
    if op.startswith("(") and ")" not in op:
        op = op.lstrip("(").strip()
    return op or "Private", phone


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    existing = data["buses"]
    coords = json.loads(COORDS_PATH.read_text(encoding="utf-8"))

    ex_ids = {b["id"] for b in existing}
    ex_regs = {clean_reg(b.get("reg_no")).replace("-", "") for b in existing if clean_reg(b.get("reg_no"))}
    ex_uodt = {
        (ultra_p(b.get("origin")), ultra_p(b.get("destination")), norm_t(b.get("departure_time")))
        for b in existing
        if b.get("departure_time")
    }

    raw = json.loads(SRC_PATH.read_text(encoding="utf-8"))
    added = []
    coords_added = 0

    for b in raw:
        u = str(b.get("detail_url", "")).rstrip("/")
        if u in SKIP_URLS:
            continue
        dep = str(b.get("departure_time", "")).strip()
        if not dep or dep == "12:00 AM":
            continue
        bn = clean_bus_name(b.get("bus_name", ""))
        bn_l = bn.lower()
        if re.match(r"^(dn|eb|ac|vs|as|s|c|e|m|kb|k|st|t|l|d)[-\s]?\d+", bn_l) or "mini" in bn_l or "ecospace" in bn_l or "ac-39" in bn_l:
            continue

        o = clean_place_name(b.get("origin", ""))
        dst = clean_place_name(b.get("destination", ""))
        if not o or not dst or o.lower() == dst.lower() or dst.lower().startswith("city "):
            continue
        stops_raw = b.get("stoppages") or []
        if len(stops_raw) < 2:
            continue

        r = clean_reg(b.get("reg_no"))
        rk = r.replace("-", "")
        if rk and rk in ex_regs:
            continue
        key = (ultra_p(o), ultra_p(dst), norm_t(dep))
        if key in ex_uodt:
            continue

        op, phone = clean_op_and_phone(b.get("operator", ""), b.get("contact_number", "Not Available !"))

        stops = []
        for idx, st in enumerate(stops_raw, 1):
            sn = clean_place_name(st.get("name", ""))
            if not sn:
                continue
            lat_s, lng_s = st.get("lat", ""), st.get("lng", "")
            if sn not in coords and lat_s and lng_s:
                try:
                    la, lo = float(lat_s), float(lng_s)
                    if 15.0 <= la <= 32.0 and 74.0 <= lo <= 98.0:
                        coords[sn] = {"lat": round(la, 6), "lng": round(lo, 6), "src": "busgo.in"}
                        coords_added += 1
                except ValueError:
                    pass
            stops.append({
                "no": idx,
                "name": sn,
                "up_time": st.get("up_time", ""),
                "down_time": st.get("down_time", ""),
            })

        if len(stops) < 2:
            continue
        o_final = stops[0]["name"]
        d_final = stops[-1]["name"]
        arr_t = str(b.get("arrival_time", "")).strip()
        if arr_t == "12:00 AM":
            arr_t = ""
        # Prevent overnight/multi-day final stop from triggering single-day up_time backward wrap
        # while keeping the real arrival_time intact (matches long-haul Shyamoli schema).
        if len(stops) >= 2 and stops[-1].get("up_time"):
            def _pm(t):
                mm = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", str(t or "").strip(), re.I)
                if not mm:
                    return None
                hh, mn, ap = int(mm.group(1)), int(mm.group(2)), mm.group(3).upper()
                if ap == "PM" and hh != 12:
                    hh += 12
                if ap == "AM" and hh == 12:
                    hh = 0
                return hh * 60 + mn

            u_vals = [_pm(x.get("up_time")) for x in stops if _pm(x.get("up_time")) is not None]
            if len(u_vals) >= 2:
                prev_m, last_m = u_vals[-2], u_vals[-1]
                if last_m < prev_m and not (prev_m >= 18 * 60 and last_m <= 9 * 60):
                    arr_t = arr_t or stops[-1]["up_time"]
                    stops[-1]["up_time"] = ""

        base_id = slugify(f"busgo-{bn}-{o_final}-{d_final}")[:72]
        bid = base_id
        n = 2
        while bid in ex_ids:
            bid = f"{base_id}-{n}"
            n += 1

        rec = {
            "id": bid,
            "bus_name": bn,
            "reg_no": r,
            "operator": op,
            "bus_type": b.get("bus_type", "Private - NON AC"),
            "origin": o_final,
            "destination": d_final,
            "departure_time": dep,
            "arrival_time": arr_t,
            "contact_number": phone,
            "depot_name": b.get("depot_name", ""),
            "route": f"{o_final} - {d_final}",
            "stoppages": stops,
            "total_stoppages": len(stops),
            "source": "busgo.in",
            "detail_url": u,
        }
        added.append(rec)
        ex_ids.add(bid)
        if rk:
            ex_regs.add(rk)
        ex_uodt.add(key)

    existing.extend(added)
    data["buses"] = existing
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    COORDS_PATH.write_text(json.dumps(coords, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"merge_interstate_rural_step2: added={len(added)}, coords_added={coords_added}, total_buses={len(existing)}")


if __name__ == "__main__":
    main()
