#!/usr/bin/env python3
"""1. Scrape 7 unseen rural/district buses from buslink.in and merge if non-duplicate.
2. Backfill missing return stop timings (down_time) on existing buses using verified
   real down_time entries from data-raw/busgo_noncity_20261231.json matched by reg_no.
"""

import html as H
import json
import re
import ssl
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
BUSGO_PATH = ROOT / "data-raw" / "busgo_noncity_20261231.json"

BUSLINK_URLS = [
    "https://buslink.in/bus/narayani-wb553855-300",
    "https://buslink.in/bus/rahul-wb870426-349",
    "https://buslink.in/bus/mitra-wb314783-359",
    "https://buslink.in/bus/mitra-wb317096-370",
    "https://buslink.in/bus/tribeni-wb49b1545-510",
    "https://buslink.in/bus/baba-bholanath-wb67c2148-749",
    "https://buslink.in/bus/western-diamond-wb33p0217-1082",
]

UA = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/124.0.0.0 Mobile Safari/537.36",
    "Accept": "text/html",
}
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def clean_reg(s):
    r = re.sub(r"[^A-Z0-9]", "", str(s or "").upper())
    return "" if len(r) < 5 or r.startswith(("GOVTB", "SBSTC", "NBSTC", "WBTC", "PRIV")) else r


def clean_stop(s):
    s = re.sub(r"\s+", " ", H.unescape(str(s or ""))).strip()
    rep = {
        "bankura private bus terminal": "Bankura",
        "medinipur central bus stand": "Medinipur",
        "chandrakona road central bus stand": "Chandrakona Road",
        "kharagpur bus stand": "Kharagpur",
        "garhbeta bus stand": "Garhbeta",
        "temathani bus stand": "Temathani",
        "purulia bus stand": "Purulia",
        "purulia town bus stand": "Purulia",
        "bishnupur bus stand": "Bishnupur",
        "bishnupur bus terminus": "Bishnupur",
        "asansol bus stand": "Asansol",
        "contai central bus stand": "Contai",
    }
    return rep.get(s.lower(), s)


def norm_p(s):
    s = re.sub(r"\([^)]*\)", "", str(s or "").lower())
    s = re.sub(r"\b(bus\s*stand|central|private|terminal|terminus|stand)\b", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def norm_t(t):
    return re.sub(r"\s+", "", str(t or "").lower())


def parse_buslink(page, url):
    trips = []
    for raw_ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            obj = json.loads(raw_ld)
            if isinstance(obj, list):
                trips.extend([x for x in obj if isinstance(x, dict) and x.get("@type") == "BusTrip"])
            elif isinstance(obj, dict) and obj.get("@type") == "BusTrip":
                trips.append(obj)
        except Exception:
            pass
    if not trips:
        return None
    up = trips[0]
    bus_name = str(up.get("busName", "")).strip()
    reg_no = str(up.get("busNumber", "")).strip().upper()
    if not bus_name:
        return None

    # Extract clean body text tokens separated by pipe from stop sections
    body = re.split(r"<body[^>]*>", page, flags=re.I)[-1]
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    txt = re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " | ", body))).strip()
    txt = re.sub(r"(?:\s*\|\s*)+", " | ", txt)

    is_ac = bool(re.search(r"\|\s*AC\s*\|", txt) and not re.search(r"Non[-\s]?AC", txt[:1200], re.I))
    bus_type = "Private - AC" if is_ac else "Private - NON AC"

    orig_raw = up.get("departureBusStop", {}).get("name", "")
    dest_raw = up.get("arrivalBusStop", {}).get("name", "")

    # Restrict search after "Track on map" / "WhatsApp" header so hero badges ("Non AC | 5:20 AM") aren't matched
    tt_zone = txt.split("WhatsApp", 1)[-1] if "WhatsApp" in txt else txt

    # Extract Up section between "<orig> to <dest>" and "<dest> to <orig>" (or "Other buses")
    sec_pat = re.escape(orig_raw) + r"\s+to\s+" + re.escape(dest_raw)
    rev_pat = re.escape(dest_raw) + r"\s+to\s+" + re.escape(orig_raw)
    m_up = re.search(sec_pat + r"(.*?)(?:" + rev_pat + r"|Other buses)", tt_zone, re.I | re.S)
    m_dn = re.search(rev_pat + r"(.*?)(?:Other buses|$)", tt_zone, re.I | re.S)

    pair_rx = re.compile(r"\|\s*([A-Za-z][^|]{1,46}?)\s*\|\s*(\d{1,2}:\d{2}\s*(?:AM|PM))\s*(?=\|)", re.I)
    up_pairs = [(clean_stop(n), t.strip().upper()) for n, t in (pair_rx.findall(m_up.group(1)) if m_up else [])]
    dn_pairs = [(clean_stop(n), t.strip().upper()) for n, t in (pair_rx.findall(m_dn.group(1)) if m_dn else [])]

    dn_map = {}
    for sn, tm in dn_pairs:
        k = re.sub(r"[^a-z0-9]+", "", sn.lower())
        if k and tm and k not in dn_map:
            dn_map[k] = tm

    stops = []
    seen = set()
    for sn, tm in up_pairs:
        if not sn or sn.lower() in seen or "other buses" in sn.lower():
            continue
        seen.add(sn.lower())
        k = re.sub(r"[^a-z0-9]+", "", sn.lower())
        stops.append({
            "no": len(stops) + 1,
            "name": sn,
            "up_time": tm,
            "down_time": dn_map.get(k, ""),
        })

    if len(stops) < 2:
        return None

    return {
        "id": "buslink-" + re.sub(r"[^a-z0-9]+", "-", f"{bus_name}-{reg_no or stops[0]['name']}-{stops[-1]['name']}".lower()).strip("-"),
        "bus_name": bus_name,
        "reg_no": reg_no,
        "operator": "Private",
        "bus_type": bus_type,
        "origin": stops[0]["name"],
        "destination": stops[-1]["name"],
        "departure_time": stops[0]["up_time"],
        "arrival_time": stops[-1]["up_time"],
        "contact_number": "Not Available !",
        "depot_name": "",
        "route": f"{stops[0]['name']} - {stops[-1]['name']}",
        "stoppages": stops,
        "total_stoppages": len(stops),
        "source": "buslink.in",
        "detail_url": url,
    }


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data["buses"]
    ex_ids = {b["id"] for b in buses}
    ex_regs = {clean_reg(b.get("reg_no")) for b in buses if clean_reg(b.get("reg_no"))}
    ex_odt = {(norm_p(b.get("origin")), norm_p(b.get("destination")), norm_t(b.get("departure_time"))) for b in buses if b.get("departure_time")}

    # 1. Scrape and add unique unseen rural buses from buslink.in
    bl_added = 0
    for url in BUSLINK_URLS:
        try:
            time.sleep(0.15)
            page = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15, context=ctx).read().decode("utf-8", "replace")
            rec = parse_buslink(page, url)
            if not rec:
                print(f"SKIP empty: {url}")
                continue
            rk = clean_reg(rec.get("reg_no"))
            key = (norm_p(rec["origin"]), norm_p(rec["destination"]), norm_t(rec["departure_time"]))
            if (rk and rk in ex_regs) or (key in ex_odt):
                print(f"SKIP dup: {rec['bus_name']} ({rk}) {rec['origin']}->{rec['destination']} {rec['departure_time']}")
                continue
            bid = rec["id"]
            n = 2
            while bid in ex_ids:
                bid = f"{rec['id']}-{n}"
                n += 1
            rec["id"] = bid
            buses.append(rec)
            ex_ids.add(bid)
            if rk:
                ex_regs.add(rk)
            ex_odt.add(key)
            bl_added += 1
            print(f"ADDED buslink: {rec['bus_name']} ({rk}) | {rec['origin']} -> {rec['destination']} | {rec['departure_time']} | stops={len(rec['stoppages'])}")
        except Exception as e:
            print(f"ERR {url}: {e}")

    # 2. Backfill missing return stop timings from busgo_noncity_20261231.json matched by reg_no
    by_reg = {}
    for b in buses:
        rk = clean_reg(b.get("reg_no"))
        if rk:
            by_reg.setdefault(rk, []).append(b)

    bf_buses = 0
    bf_stops = 0
    if BUSGO_PATH.exists():
        bg = json.loads(BUSGO_PATH.read_text(encoding="utf-8"))
        for gb in bg:
            rk = clean_reg(gb.get("reg_no"))
            if not rk or rk not in by_reg:
                continue
            dn_map = {re.sub(r"[^a-z0-9]+", "", s.get("name", "").lower()): s.get("down_time", "") for s in gb.get("stoppages", []) if s.get("down_time")}
            if not dn_map:
                continue
            for eb in by_reg[rk]:
                # Only match when origin/dest align on same direction (not upside-down twin)
                if norm_p(eb.get("origin")) != norm_p(gb.get("origin")) and norm_p(eb.get("destination")) != norm_p(gb.get("destination")):
                    continue
                hit = 0
                for st in eb.get("stoppages", []):
                    if not st.get("down_time"):
                        k = re.sub(r"[^a-z0-9]+", "", st.get("name", "").lower())
                        if k in dn_map:
                            st["down_time"] = dn_map[k]
                            hit += 1
                if hit:
                    bf_buses += 1
                    bf_stops += hit

    data["buses"] = buses
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SUMMARY: buslink_added={bl_added}, return_backfilled_buses={bf_buses}, return_backfilled_stops={bf_stops}, total_buses={len(buses)}")


if __name__ == "__main__":
    main()
