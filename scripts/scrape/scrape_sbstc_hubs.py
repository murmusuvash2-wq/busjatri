#!/usr/bin/env python3
"""Scrape live SBSTC bus schedules across major WB bus stands/depots from:
1. Official sbstconline.co.in (PrimeFaces search across major depot/hub pairs)
2. busgo.in SBSTC pages (sitemap-buses.xml filtered to *sbstc* with real stops/times)
3. wbbus.in SBSTC pages (sitemap.xml filtered to *sbstc*)

Saves raw extracted data into data-raw/sbstc_hubs_scraped.json without modifying busjatri_data.json.
"""
import concurrent.futures
import datetime
import html as H
import http.cookiejar
import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_FILE = ROOT / "data-raw" / "sbstc_hubs_scraped.json"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

# Verified official station IDs from sbstconline.co.in autocomplete
HUBS = {
    "KOL": ("733", "KOL-KOLKATA (ESPLANADE)", "Kolkata (Esplanade)"),
    "KNMY": ("681", "করুণাময়েই KNMY-KARUNAMOYEE", "Karunamoyee"),
    "GR": ("477", "গারিয়া GR-GARIA", "Garia"),
    "DCTC": ("435", "দুর্গাপুর সিটি সেন্টার DCTC-DURGAPUR CITY CENTER", "Durgapur"),
    "DGP": ("1286", " DGP-DURGAPUR STN", "Durgapur (Station)"),
    "ASN": ("79", "আসানসোল ASN-ASANSOL", "Asansol"),
    "BNK": ("27", "বাঁকুরা BNK-BANKURA", "Bankura"),
    "PRL": ("1024", "পুরুলিয়া PRL-PURULIA", "Purulia"),
    "BWN": ("278", " BWN-BURDWAN", "Bardhaman"),
    "MID": ("851", "মিডনাপুর MID-MIDNAPUR", "Medinipur"),
    "DIG": ("411", "দিঘা DIG-DIGHA", "Digha"),
    "HAL": ("531", "হলদিয়া HAL-HALDIA", "Haldia"),
    "JHAR": ("601", "ঝারগ্রাম JHAR-JHARGRAM", "Jhargram"),
    "SURI": ("16", "সুরি SURI-SURI", "Suri"),
    "RAMP": ("1062", "রামপুরহাত RAMP-RAMPURHAT", "Rampurhat"),
    "BRP": ("26", "বেরহামপুর BRP-BERHAMPUR", "Berhampore"),
    "BRST": ("161", "বারাসাত BRST-BARASAT", "Barasat"),
    "HBRA": ("529", "হাবরা HBRA-HABRA", "Habra"),
    "ARAM": ("71", "আরামবাগ ARAM-ARAMBAG", "Arambagh"),
    "KGP": ("29", "খড়গপুর KGP-KHARAGPUR", "Kharagpur"),
    "BSNP": ("28", "বিষ্ণুপুর BSNP-BISHNUPUR", "Bishnupur"),
    "BLP": ("254", "বলপুর BLP-BOLPUR", "Bolpur"),
    "KTW": ("689", "কাতওয়া KTW-KATWA", "Katwa"),
    "KAL": ("644", "কালনা KAL-KALNA", "Kalna"),
    "MLD": ("815", "মালদা MLD-MALDA", "Malda"),
    "SLG": ("1168", " SLG-SILIGURI TENZING NORGAY CENTRAL BUS STAN", "Siliguri"),
    "CHTRNJ": ("331", "চিত্তরঞ্জন CHTRNJ-CHITTARANJAN", "Chittaranjan"),
    "JMSHP": ("586", "JAMSHEDUR/TATA JMSHP-JAMSHEDPUR", "Tatanagar"),
    "FRKK": ("447", "ফারাক্কা FRKK-FARAKKA", "Farakka"),
    "CNT": ("342", "কনটাই CNT-CONTAI", "Contai"),
    "JHLA": ("599", "ঝালদা JHLA-JHALDA", "Jhalda"),
    "KHTRA": ("715", "খত্রা KHTRA-KHATRA", "Khatra"),
    "KRGR": ("741", "কৃষ্ণনগর KRGR-KRISHNANAGAR", "Krishnanagar"),
    "NBDP": ("887", "নাবাদউইপ NBDP-NABADWIP", "Nabadwip"),
}

# Major depot corridors (both directions queried!)
UNDIRECTED_PAIRS = [
    ("KOL", "DCTC"), ("KOL", "ASN"), ("KOL", "BNK"), ("KOL", "PRL"), ("KOL", "BWN"),
    ("KOL", "MID"), ("KOL", "DIG"), ("KOL", "HAL"), ("KOL", "JHAR"), ("KOL", "SURI"),
    ("KOL", "RAMP"), ("KOL", "BRP"), ("KOL", "ARAM"), ("KOL", "KGP"), ("KOL", "BLP"),
    ("KOL", "KTW"), ("KOL", "KAL"), ("KOL", "MLD"), ("KOL", "SLG"), ("KOL", "JMSHP"),
    ("KOL", "FRKK"), ("KOL", "CNT"), ("KOL", "JHLA"), ("KOL", "KHTRA"), ("KOL", "KRGR"), ("KOL", "NBDP"),
    ("KNMY", "DCTC"), ("KNMY", "ASN"), ("KNMY", "BNK"), ("KNMY", "PRL"), ("KNMY", "BWN"),
    ("KNMY", "MID"), ("KNMY", "DIG"), ("KNMY", "HAL"), ("KNMY", "JHAR"), ("KNMY", "SURI"),
    ("KNMY", "RAMP"), ("KNMY", "BRP"), ("KNMY", "BLP"), ("KNMY", "JHLA"), ("KNMY", "MLD"), ("KNMY", "SLG"),
    ("GR", "DCTC"), ("GR", "DIG"), ("GR", "HAL"), ("GR", "BNK"), ("GR", "MID"), ("GR", "JHAR"),
    ("DCTC", "BNK"), ("DCTC", "PRL"), ("DCTC", "ASN"), ("DCTC", "BWN"), ("DCTC", "MID"),
    ("DCTC", "DIG"), ("DCTC", "HAL"), ("DCTC", "JHAR"), ("DCTC", "SURI"), ("DCTC", "RAMP"),
    ("DCTC", "BRP"), ("DCTC", "SLG"), ("DCTC", "MLD"), ("DCTC", "JMSHP"), ("DCTC", "BLP"), ("DCTC", "KTW"),
    ("ASN", "DIG"), ("ASN", "HAL"), ("ASN", "BNK"), ("ASN", "PRL"), ("ASN", "MID"),
    ("ASN", "BRP"), ("ASN", "SLG"), ("ASN", "MLD"), ("ASN", "SURI"), ("ASN", "CHTRNJ"),
    ("BNK", "PRL"), ("BNK", "DIG"), ("BNK", "HAL"), ("BNK", "BWN"), ("BNK", "MID"),
    ("BNK", "JHAR"), ("BNK", "SLG"), ("BNK", "BRP"),
    ("PRL", "DIG"), ("PRL", "HAL"), ("PRL", "BWN"), ("PRL", "MID"), ("PRL", "FRKK"), ("PRL", "SLG"), ("PRL", "ARAM"),
    ("BWN", "DIG"), ("BWN", "HAL"), ("BWN", "MID"), ("BWN", "JHAR"), ("BWN", "SURI"), ("BWN", "BRP"), ("BWN", "KTW"),
    ("MID", "DIG"), ("MID", "HAL"), ("MID", "SLG"), ("MID", "BRP"), ("MID", "SURI"),
    ("DIG", "HAL"), ("DIG", "JHAR"), ("DIG", "SURI"), ("DIG", "BRP"), ("DIG", "BRST"), ("DIG", "HBRA"),
    ("DIG", "SLG"), ("DIG", "MLD"), ("DIG", "KAL"), ("DIG", "KTW"), ("DIG", "NBDP"),
    ("HAL", "JHAR"), ("HAL", "CHTRNJ"), ("HAL", "SURI"), ("HAL", "BRP"), ("HAL", "SLG"),
    ("BRST", "DCTC"), ("BRST", "BNK"), ("BRST", "MID"), ("HBRA", "DCTC"), ("HBRA", "BNK"), ("HBRA", "MID"),
    ("ARAM", "DIG"), ("ARAM", "BNK"), ("ARAM", "DCTC"),
]


def norm_t24(t):
    m = re.search(r"(\d{1,2}):(\d{2})", str(t or ""))
    if not m:
        return ""
    h, mn = int(m.group(1)), int(m.group(2))
    if h >= 24 or mn >= 60:
        return ""
    ap = "PM" if h >= 12 else "AM"
    h12 = h % 12 or 12
    return f"{h12}:{mn:02d} {ap}"


def scrape_sbstconline():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=CTX),
    )
    opener.addheaders = [("User-Agent", UA), ("Accept", "text/html,application/xhtml+xml,*/*")]
    tmr = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%d/%m/%Y")

    def init_home():
        h = opener.open("https://sbstconline.co.in/", timeout=15).read().decode("utf-8", "replace")
        m_sf = re.search(r'<form id="search"[^>]*action="([^"]+)"[^>]*>(.*?)</form>', h, re.S)
        act = m_sf.group(1).replace("&amp;", "&")
        vs = re.search(r'name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', m_sf.group(2)).group(1)
        btn = re.search(r'<button id="([^"]+)"[^>]*type="submit"', m_sf.group(2)).group(1)
        return act, vs, btn

    pairs = []
    for a, b in UNDIRECTED_PAIRS:
        pairs.append((a, b))
        pairs.append((b, a))

    services = {}
    act, vs, btn = init_home()

    for idx, (fk, tk) in enumerate(pairs):
        fid, flbl, fname = HUBS[fk]
        tid, tlbl, tname = HUBS[tk]
        for attempt in range(2):
            try:
                form_data = urllib.parse.urlencode({
                    "search": "search",
                    "search:fromStopPojo_input": flbl,
                    "search:fromStopPojo_hinput": fid,
                    "search:toStopPojo_input": tlbl,
                    "search:toStopPojo_hinput": tid,
                    "search:popup2_input": tmr,
                    btn: btn,
                    "javax.faces.ViewState": vs,
                }).encode()
                res_html = opener.open(
                    urllib.request.Request(
                        "https://sbstconline.co.in" + act,
                        data=form_data,
                        headers={"Content-Type": "application/x-www-form-urlencoded", "Referer": "https://sbstconline.co.in/"},
                    ),
                    timeout=18,
                ).read().decode("utf-8", "replace")

                trs = re.findall(r'<tr data-ri="\d+"[^>]*>(.*?)</tr>', res_html, re.S)
                for tr in trs:
                    svc_m = re.search(r'value="([A-Z0-9/-]+)"', tr)
                    svc_code = svc_m.group(1) if svc_m else ""
                    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", re.sub(r"<(?:script|style)[^>]*>.*?</(?:script|style)>", "", tr, flags=re.S | re.I)))
                    parts = [p.strip() for p in txt.split("|") if p.strip()]
                    if len(parts) < 5:
                        continue
                    title_line = parts[0]
                    m_fare = re.search(r"₹\s*([\d.]+)", txt)
                    fare = f"Rs. {int(float(m_fare.group(1)))}" if m_fare else ""
                    m_tm = re.search(r"(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})", txt)
                    dep24, arr24 = (m_tm.group(1), m_tm.group(2)) if m_tm else ("", "")
                    btype = next((p for p in parts if p in ("EXPRESS", "AC", "VOLVO", "NON AC", "ORDINARY", "DELUXE")), "EXPRESS")
                    m_dur = re.search(r"(\d{2}:\d{2}HRS)", txt)
                    dur = m_dur.group(1) if m_dur else ""
                    # Route cell is after "Available" header
                    route_label = ""
                    if "Available" in parts:
                        ai = parts.index("Available")
                        if ai + 1 < len(parts):
                            route_label = parts[ai + 1]
                    sig = f"{svc_code}|{title_line}|{dep24}|{fk}->{tk}"
                    # Deduplicate by physical service code + title_line when available, else route+dep
                    dedup_key = f"{svc_code}|{title_line}" if svc_code and svc_code != "-" else f"{title_line}|{dep24}|{route_label}"
                    rec = {
                        "source": "sbstconline.co.in",
                        "service_code": svc_code,
                        "title": title_line,
                        "route_label": route_label,
                        "bus_type": btype,
                        "fare": fare,
                        "query_from": fname,
                        "query_to": tname,
                        "dep_at_query": norm_t24(dep24),
                        "arr_at_query": norm_t24(arr24),
                        "duration": dur,
                    }
                    if dedup_key not in services:
                        services[dedup_key] = rec
                    else:
                        # Keep direct origin match if current query starts at route origin
                        rl_low = route_label.lower()
                        if rl_low.startswith(fname.split()[0].lower()):
                            services[dedup_key] = rec
                # Extract ViewState for next query via frmModSearch OR re-init home cleanly
                break
            except Exception:
                if attempt == 0:
                    act, vs, btn = init_home()
                    time.sleep(0.5)
        if (idx + 1) % 30 == 0:
            print(f"  [sbstconline] {idx+1}/{len(pairs)} pairs queried, unique services={len(services)}", flush=True)
        # Re-use home viewstate or refresh every 20 queries to keep session fresh
        if (idx + 1) % 20 == 0:
            act, vs, btn = init_home()
        time.sleep(0.12)

    print(f"  [sbstconline] DONE {len(pairs)} pairs, unique services={len(services)}")
    return list(services.values())


def fetch_plain(url):
    for att in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=12, context=CTX) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            time.sleep(0.4)
    return ""


def scrape_busgo_sbstc():
    sm = fetch_plain("https://busgo.in/sitemap-buses.xml")
    urls = sorted(set(u.rstrip("/") for u in re.findall(r"<loc>(.*?)</loc>", sm) if "sbstc" in u.lower()))
    out = []

    def parse_bg(u):
        h = fetch_plain(u)
        if not h:
            return None
        mt = re.search(r"<title>(.*?)</title>", h, re.S)
        t_clean = H.unescape(mt.group(1)) if mt else ""
        m_hd = re.search(r"^(.+?)\s+Bus\s+Timetable.*?–\s*(.+?)\s+to\s+(.+?)\s*\(([^)]+)\)", t_clean, re.I)
        bname = m_hd.group(1).strip() if m_hd else u.split("/")[-1]
        orig = m_hd.group(2).strip() if m_hd else ""
        dest = m_hd.group(3).strip() if m_hd else ""
        reg = m_hd.group(4).strip() if m_hd else ""

        up_trips = {}
        dn_trips = {}
        for m in re.finditer(r'data-tl-dir="(up|down)"\s+data-tl-trip="(\d+)"\s+data-stop-name="([^"]*)"\s+data-stop-time="([^"]*)"', h):
            dr, tid, sn, st = m.groups()
            sn = H.unescape(sn).strip()
            tm = norm_t24(st)
            (up_trips if dr == "up" else dn_trips).setdefault(tid, []).append({"name": sn, "time": tm})

        return {
            "source": "busgo.in",
            "url": u,
            "bus_name": bname,
            "reg_no": reg,
            "origin": orig,
            "destination": dest,
            "up_trips": up_trips,
            "down_trips": dn_trips,
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(parse_bg, urls):
            if r:
                out.append(r)
    print(f"  [busgo SBSTC] DONE {len(out)} / {len(urls)}")
    return out


def scrape_wbbus_sbstc():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import scrape_wbbus_all as sw
    sm = fetch_plain("https://wbbus.in/sitemap.xml")
    urls = sorted(set(u.rstrip("/") for u in re.findall(r"<loc>(.*?)</loc>", sm) if "/bus/" in u and "sbstc" in u.lower()))
    out = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for u, h in zip(urls, ex.map(fetch_plain, urls)):
            rec = sw.parse_bus_page(h, u)
            if rec:
                out.append(rec)
    print(f"  [wbbus SBSTC] DONE {len(out)} / {len(urls)}")
    return out


def main():
    print("Scraping live SBSTC across 34 major WB stands...")
    sb_online = scrape_sbstconline()
    bg_sbstc = scrape_busgo_sbstc()
    wb_sbstc = scrape_wbbus_sbstc()
    payload = {
        "scraped_at": datetime.datetime.now().isoformat(),
        "sbstconline": sb_online,
        "busgo_sbstc": bg_sbstc,
        "wbbus_sbstc": wb_sbstc,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved -> {OUT_FILE}: sbstconline={len(sb_online)}, busgo={len(bg_sbstc)}, wbbus={len(wb_sbstc)}")


if __name__ == "__main__":
    main()
