#!/usr/bin/env python3
"""Fetch unscraped non-city bus pages from busgo.in/sitemap-buses.xml
(skipping Kolkata city/mini routes like pbg2026*, -mini150*, and pure city route prefixes),
extracting verified metadata, verified stop times (ignoring estimated ~times), and stop coordinates.
Saves raw parsed records to data-raw/busgo_noncity_20261231.json.
"""
import concurrent.futures
import html as H
import json
import re
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "busjatri_data.json"
OUT_FILE = ROOT / "data-raw" / "busgo_noncity_20261231.json"

UA = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/124.0.0.0 Mobile Safari/537.36",
    "Accept": "text/html,application/xml",
}
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def fetch_text(url, retries=3):
    for attempt in range(retries):
        try:
            time.sleep(0.10)
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2.5 * (attempt + 1))
                continue
            if attempt == retries - 1:
                return None
            time.sleep(0.6)
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(0.6)
    return None


def fmt_12h(hhmm):
    m = re.match(r"^(\d{1,2}):(\d{2})$", (hhmm or "").strip())
    if not m:
        return ""
    h, mn = int(m.group(1)), int(m.group(2))
    if h >= 24 or mn >= 60:
        return ""
    mer = "AM" if h < 12 else "PM"
    h12 = 12 if h % 12 == 0 else h % 12
    return f"{h12}:{mn:02d} {mer}"


def strip_tags(s):
    return re.sub(r"\s+", " ", H.unescape(H.unescape(re.sub(r"<[^>]+>", " ", s or "")))).strip()


def clean_place(s):
    s = strip_tags(s)
    # Remove trailing Bengali transliteration or badges if any crept in
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_field(page, label_regex):
    m = re.search(
        r'<(?:div|span|dt|th)[^>]*class="[^"]*(?:meta-label|detail-label|info-label|label)[^"]*"[^>]*>\s*'
        + label_regex +
        r'\s*</(?:div|span|dt|th)>\s*<(?:div|span|dd|td)[^>]*>(.*?)</(?:div|span|dd|td)>',
        page, re.I | re.S,
    )
    if m:
        return strip_tags(m.group(1))
    return ""


def parse_busgo_page(page, url):
    if not page:
        return None

    m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.I | re.S)
    bus_name = strip_tags(m_h1.group(1)) if m_h1 else ""
    if not bus_name:
        return None

    # Extract route Origin / Destination from breadcrumb or From/To cards
    origin = dest = ""
    m_bc = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema\.org","@type":"BreadcrumbList".*?)</script>', page, re.S)
    if m_bc:
        try:
            bc = json.loads(m_bc.group(1))
            els = bc.get("itemListElement") or []
            if len(els) >= 2:
                rt = els[1].get("name", "")
                if " to " in rt.lower():
                    p0, p1 = re.split(r"\s+to\s+", rt, maxsplit=1, flags=re.I)
                    origin, dest = p0.strip(), p1.strip()
        except Exception:
            pass

    # Parse timeline-item stops (strictly up dir trip=0 for primary onward, plus down trip=0 for return!)
    items = re.findall(
        r'<div class="timeline-item[^"]*"[^>]*'
        r'data-tl-dir="(up|down)"[^>]*'
        r'data-tl-trip="(\d+)"[^>]*'
        r'data-stop-name="([^"]*)"[^>]*'
        r'data-stop-time="([^"]*)"[^>]*'
        r'data-lat="([^"]*)"[^>]*'
        r'data-lng="([^"]*)"',
        page, re.S,
    )

    up_stops = []
    dn_stops = []
    seen_up = set()
    seen_dn = set()
    for ddir, trip, sname, stime, lat, lng in items:
        if trip != "0":
            continue
        sn = H.unescape(sname).strip()
        t12 = fmt_12h(stime)
        if ddir == "up" and sn and sn.lower() not in seen_up:
            seen_up.add(sn.lower())
            up_stops.append({"name": sn, "time": t12, "lat": lat, "lng": lng})
        elif ddir == "down" and sn and sn.lower() not in seen_dn:
            seen_dn.add(sn.lower())
            dn_stops.append({"name": sn, "time": t12, "lat": lat, "lng": lng})

    if not up_stops:
        return None

    if not origin:
        origin = up_stops[0]["name"]
    if not dest:
        dest = up_stops[-1]["name"]

    # Map return times onto matching up_stops by normalized name
    dn_map = {}
    for ds in dn_stops:
        k = re.sub(r"[^a-z0-9]+", "", ds["name"].lower())
        if k and ds["time"]:
            dn_map[k] = ds["time"]

    stoppages = []
    for idx, us in enumerate(up_stops, 1):
        k = re.sub(r"[^a-z0-9]+", "", us["name"].lower())
        stoppages.append({
            "no": idx,
            "name": us["name"],
            "up_time": us["time"],
            "down_time": dn_map.get(k, ""),
            "lat": us["lat"],
            "lng": us["lng"],
        })

    # Reg / Agency / Bus Type from HTML body text blocks
    body = re.split(r"<body[^>]*>", page, flags=re.I)[-1]
    body_txt = re.sub(r"\s+", " ", strip_tags(body))

    reg_no = ""
    m_reg = re.search(r"Registration no\s+([A-Z0-9 -]{4,20}?)(?=\s+(?:Agency|Distance|Fare|Route|$))", body_txt, re.I)
    if m_reg:
        cand = m_reg.group(1).strip().upper()
        if not cand.startswith("PRIV") and not cand.startswith("PBG") and not cand.startswith("MINI"):
            reg_no = cand

    agency = ""
    m_ag = re.search(r"Agency\s+(.*?)(?=\s+(?:Distance|Fare|Route\s*&|$))", body_txt, re.I)
    if m_ag:
        agency = m_ag.group(1).strip()

    # Check AC vs Non-AC & Govt vs Private
    is_ac = bool(re.search(r"\bAC\b(?!\s*No)", body_txt[:1500]) and not re.search(r"\bNon[-\s]?AC\b", body_txt[:1500], re.I))
    upper_name = bus_name.upper()
    upper_ag = agency.upper()
    is_govt = any(g in (upper_name + " " + upper_ag + " " + url.upper()) for g in ("SBSTC", "NBSTC", "WBTC", "CSTC", "OSRTC", "BSRTC", "APSTS", "JSRTC", "ASTC", "SNT"))

    if is_govt:
        if "SBSTC" in upper_name or "SBSTC" in url.upper():
            bus_type = "Government - AC" if is_ac else "Government - SBSTC"
            op = "SBSTC"
        elif "NBSTC" in upper_name or "NBSTC" in url.upper():
            bus_type = "Government - AC" if is_ac else "Government - NON AC"
            op = "NBSTC"
        elif "WBTC" in upper_name or "WBTC" in url.upper() or "CSTC" in upper_name:
            bus_type = "Government - AC" if is_ac else "Government - NON AC"
            op = "WBTC"
        else:
            bus_type = "Government - AC" if is_ac else "Government - NON AC"
            op = agency or bus_name.split()[0]
    else:
        bus_type = "Private - AC" if is_ac else "Private - NON AC"
        op = agency or bus_name

    dep_time = stoppages[0]["up_time"]
    arr_time = stoppages[-1]["up_time"]

    return {
        "bus_name": bus_name,
        "reg_no": reg_no,
        "operator": op[:45],
        "bus_type": bus_type,
        "origin": origin,
        "destination": dest,
        "departure_time": dep_time,
        "arrival_time": arr_time,
        "contact_number": "Not Available !",
        "depot_name": "",
        "route": f"{origin} - {dest}",
        "stoppages": stoppages,
        "total_stoppages": len(stoppages),
        "detail_url": url,
        "source": "busgo.in",
    }


def main():
    existing_data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    existing_urls = {(b.get("detail_url") or "").strip().rstrip("/") for b in existing_data.get("buses", []) if b.get("detail_url")}
    existing_regs = {re.sub(r"[^A-Z0-9]", "", (b.get("reg_no") or "").upper()) for b in existing_data.get("buses", []) if b.get("reg_no") and not (b.get("reg_no") or "").upper().startswith("GOVTB")}

    bg_xml = fetch_text("https://busgo.in/sitemap-buses.xml")
    if not bg_xml:
        raise RuntimeError("Failed to fetch busgo.in sitemap-buses.xml")
    bg_urls = sorted(set(re.findall(r"<loc>(https://busgo\.in/bus/[^<]+)</loc>", bg_xml)))

    to_scrape = []
    for u in bg_urls:
        u2 = u.rstrip("/")
        ul = u2.lower()
        if u2 in existing_urls:
            continue
        if "-pbg2026" in ul or "-mini150" in ul or "-mini-" in ul:
            continue
        m = re.search(r"-((?:wb|jh|od|br|sk|as)\d+[a-z]*\d+)(?:-|$)", ul)
        if m and m.group(1).upper() in existing_regs:
            continue
        slug = ul.split("/bus/")[-1]
        if re.match(r"^(\d+[a-z]?|eb-\d+|c-\d+[a-z]?|s-\d+[a-z]?|ac-\d+[a-z]?|vs-\d+|e-\d+|m-\d+|dn-\d+|kb-\d+|k-\d+|st-\d+|t-\d+)-", slug) and not any(
            x in slug for x in ["digha", "durgapur", "asansol", "haldia", "malda", "siliguri", "mayapur", "burdwan", "krishnanagar", "tarapith", "bankura", "purulia"]
        ):
            continue
        to_scrape.append(u2)

    print(f"busgo.in non-city URLs to scrape: {len(to_scrape)}", flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        fmap = {ex.submit(fetch_text, u): u for u in to_scrape}
        for i, fut in enumerate(concurrent.futures.as_completed(fmap), 1):
            u = fmap[fut]
            try:
                h = fut.result()
                b = parse_busgo_page(h, u)
                if b and b.get("origin") and b.get("destination"):
                    results.append(b)
            except Exception:
                pass
            if i % 100 == 0 or i == len(to_scrape):
                print(f"[{i}/{len(to_scrape)}] parsed={len(results)}", flush=True)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(results)} buses -> {OUT_FILE}", flush=True)


if __name__ == "__main__":
    main()
