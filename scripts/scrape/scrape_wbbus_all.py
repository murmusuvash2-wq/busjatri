#!/usr/bin/env python3
"""
Crawl wbbus.in/allbus pages 1..79, collect bus URLs, filter against existing
BusJatri buses, and fetch complete timetables + stoppages concurrently.
Saves results into data-raw/wbbus_full_scraped.json.
"""
import concurrent.futures
import html as H
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "busjatri_data.json"
OUT_FILE = ROOT / "data-raw" / "wbbus_full_scraped.json"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def clean(s):
    return (s or "").strip()


def fetch_page(url, retries=3):
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(retries):
        try:
            time.sleep(0.25)
            with urllib.request.urlopen(req, timeout=14, context=ctx) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2.5 * (attempt + 1))
                continue
            if attempt == retries - 1:
                return None
            time.sleep(0.8)
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(0.8)
    return None


def _tile_val(html, label_pat):
    m = re.search(
        r'spec-tile-label[^>]*>[^<]*(?:<[^>]+>[^<]*</[^>]+>)?[^<]*' + label_pat +
        r'.*?</div>\s*<div class="spec-tile-value[^"]*"[^>]*>(.*?)</div>',
        html, re.I | re.S,
    )
    if not m:
        return ""
    return clean(H.unescape(H.unescape(re.sub(r'<[^>]+>', ' ', m.group(1)))))


def parse_bus_page(html, url):
    if not html:
        return None

    b = {}
    # Extract metadata: support both modern .spec-tile/.tt-row and legacy table layout
    m_name = re.search(r"Bus Name\s*:\s*</td>\s*<td>\s*<span>(.*?)</span>", html, re.I)
    if m_name:
        b["bus_name"] = clean(H.unescape(H.unescape(m_name.group(1))))
    else:
        m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
        h1_txt = clean(H.unescape(H.unescape(re.sub(r"<[^>]+>", " ", m_h1.group(1))))) if m_h1 else ""
        if not h1_txt:
            m_t = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
            if m_t:
                h1_txt = clean(H.unescape(m_t.group(1)).split(" - ")[0])
        b["bus_name"] = h1_txt

    m_reg = re.search(r"Registration Number\s*:\s*</td>\s*<td>\s*<span[^>]*>(.*?)</span>", html, re.I)
    reg_tile = m_reg.group(1) if m_reg else _tile_val(html, r"Registration\s*No\.?")
    b["reg_no"] = clean(H.unescape(reg_tile)).upper()

    m_type = re.search(r"Bus Type\s*:\s*</td>\s*<td>\s*<span>(.*?)</span>", html, re.I)
    if m_type:
        b["bus_type"] = clean(H.unescape(m_type.group(1)))
    else:
        bt_tile = _tile_val(html, r"(?:Bus\s*Type|Category)")
        badges = [clean(re.sub(r"\s+", " ", x)) for x in re.findall(r'class="[^"]*badge[^"]*"[^>]*>(.*?)</span>', html, re.S)]
        badge_txt = " ".join(badges).lower()
        if bt_tile:
            b["bus_type"] = bt_tile
        elif "government" in badge_txt or "sbstc" in b["bus_name"].upper() or "nbstc" in b["bus_name"].upper():
            b["bus_type"] = "Government - AC" if " ac" in badge_txt and "non" not in badge_txt else "Government - NON AC"
        elif " ac" in badge_txt and "non" not in badge_txt:
            b["bus_type"] = "Private - AC"
        else:
            b["bus_type"] = "Private - NON AC"

    m_agency = re.search(r"Agency Name\s*:\s*</td>\s*<td>\s*<span>(.*?)</span>", html, re.I)
    agency = clean(H.unescape(m_agency.group(1))) if m_agency else _tile_val(html, r"(?:Agency|Operator)")

    m_contact = re.search(r'href=["\']tel:([0-9 +()-]+)["\']', html, re.I)
    b["contact_number"] = clean(m_contact.group(1)) if m_contact else "Not Available !"

    m_depot = re.search(r"Depot Name\s*:\s*</td>\s*<td>\s*<span>(.*?)</span>", html, re.I)
    b["depot_name"] = clean(H.unescape(m_depot.group(1))) if m_depot else _tile_val(html, r"Depot")

    # Determine operator
    if agency:
        b["operator"] = agency
    elif "SBSTC" in b["bus_name"].upper():
        b["operator"] = "SBSTC"
    elif "NBSTC" in b["bus_name"].upper():
        b["operator"] = "NBSTC"
    elif "WBTC" in b["bus_name"].upper() or "CSTC" in b["bus_name"].upper():
        b["operator"] = "WBTC"
    else:
        b["operator"] = "—"

    # Extract Stoppages (new .tt-row layout first, fallback to legacy .row.sud)
    stoppages = []
    tt_chunks = re.split(r'<div class="[^"]*\btt-row\b[^"]*"[^>]*>', html)
    if len(tt_chunks) > 1:
        for chunk in tt_chunks[1:]:
            chunk = chunk.split('<!--', 1)[0]
            m_num = re.search(r'class="tt-stop-num"[^>]*>\s*(\d+)', chunk)
            m_up = re.search(r'class="tt-time-up"[^>]*>.*?(\d{1,2}:\d{2}\s*(?:AM|PM|Noon))', chunk, re.I | re.S)
            m_nm = re.search(r'class="tt-stop-link"[^>]*>(.*?)</a>', chunk, re.I | re.S)
            if not m_nm:
                m_nm = re.search(r'class="col-5[^"]*"[^>]*>(.*?)</div>', chunk, re.I | re.S)
            m_dn = re.search(r'class="tt-time-down"[^>]*>.*?(\d{1,2}:\d{2}\s*(?:AM|PM|Noon))', chunk, re.I | re.S)
            name_clean = clean(re.sub(r'\s+', ' ', H.unescape(H.unescape(re.sub(r'<[^>]+>', '', m_nm.group(1)))))) if m_nm else ""
            up_time = clean(m_up.group(1)) if m_up else ""
            down_time = clean(m_dn.group(1)) if m_dn else ""
            num = int(m_num.group(1)) if m_num else len(stoppages) + 1
            if name_clean and name_clean != "#" and "Stoppage" not in name_clean:
                stoppages.append({"no": num, "name": name_clean, "up_time": up_time, "down_time": down_time})
    else:
        for row_html in re.finditer(r'<div class=\"row sud[^\"]*\"[^>]*>(.*?)</div>\s*</div>', html, re.DOTALL):
            cols = re.findall(r'<div class=\"col-[^\"]*\"[^>]*>(.*?)</div>', row_html.group(1), re.DOTALL)
            if len(cols) >= 4:
                num_clean = re.sub(r'<[^>]+>', '', cols[0]).strip()
                num = int(num_clean) if num_clean.isdigit() else len(stoppages) + 1
                up_match = re.search(r'(\d{1,2}:\d{2}\s*(?:AM|PM|Noon))', cols[1], re.I)
                up_time = up_match.group(1).strip() if up_match else ""
                name_clean = clean(H.unescape(re.sub(r'<[^>]+>', '', cols[2])))
                down_match = re.search(r'(\d{1,2}:\d{2}\s*(?:AM|PM|Noon))', cols[3], re.I)
                down_time = down_match.group(1).strip() if down_match else ""
                if name_clean and name_clean != "#" and "Stoppage" not in name_clean:
                    stoppages.append({"no": num, "name": name_clean, "up_time": up_time, "down_time": down_time})

    b["stoppages"] = stoppages
    b["total_stoppages"] = len(stoppages)
    b["detail_url"] = url
    b["source"] = "wbbus.in"

    if stoppages:
        b["origin"] = stoppages[0]["name"]
        b["destination"] = stoppages[-1]["name"]
        b["departure_time"] = stoppages[0]["up_time"]
        b["arrival_time"] = stoppages[-1]["up_time"]
    else:
        # Fallback from URL slug: /bus/<name>-<reg>-<orig>-<dest>-<id>
        parts = url.rstrip("/").split("/")[-1].split("-")
        b["origin"] = ""
        b["destination"] = ""
        b["departure_time"] = ""
        b["arrival_time"] = ""

    b["route"] = f"{b['origin']} - {b['destination']}" if b["origin"] and b["destination"] else ""

    # Estimate arrival if missing
    if b["departure_time"] and not b["arrival_time"] and len(stoppages) > 1:
        m_t = re.search(r'(\d{1,2}):(\d{2})\s*(AM|PM)', b["departure_time"], re.I)
        if m_t:
            h, mn, mer = int(m_t.group(1)), int(m_t.group(2)), m_t.group(3).upper()
            if mer == "PM" and h != 12: h += 12
            if mer == "AM" and h == 12: h = 0
            dur = max(40, len(stoppages) * 7)
            tot = (h * 60 + mn + dur) % (24 * 60)
            ah, am = tot // 60, tot % 60
            amer = "AM" if ah < 12 else "PM"
            ah12 = 12 if ah in (0, 12) else ah % 12
            b["arrival_time"] = f"{ah12}:{am:02d} {amer}"

    return b


def main():
    print("Step 1: Collecting all bus URLs across pages 1..85 of wbbus.in...")
    page_urls = [f"https://wbbus.in/allbus?page={p}" for p in range(1, 86)]
    bus_links = set()

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_to_page = {executor.submit(fetch_page, p): p for p in page_urls}
        for future in concurrent.futures.as_completed(future_to_page):
            html = future.result()
            if html:
                links = re.findall(r'href=[\"\'](https://wbbus\.in/bus/[^\"\']+)[\"\']', html)
                bus_links.update(links)

    print(f"Total bus URLs found on wbbus.in: {len(bus_links)}")

    # Load existing BusJatri database to filter out duplicates
    with open(DATA_FILE, encoding="utf-8") as f:
        existing_data = json.load(f)

    existing_urls = set()
    existing_regs = set()
    for b in existing_data.get("buses", []):
        url = (b.get("detail_url") or "").strip().rstrip("/")
        if url: existing_urls.add(url)
        reg = (b.get("reg_no") or "").strip().upper()
        if reg and reg not in ("—", "-") and not reg.startswith("GOVTB"):
            existing_regs.add(reg)

    print(f"Existing detail URLs in BusJatri: {len(existing_urls)}")
    to_scrape = []
    skipped_by_reg = 0
    for u in sorted(bus_links):
        u2 = u.rstrip("/")
        if u2 in existing_urls:
            continue
        m_r = re.search(r'-(wb\d+[a-z]+\d+|govtb\d+)-', u2.lower())
        if m_r and m_r.group(1).upper() in existing_regs:
            skipped_by_reg += 1
            continue
        to_scrape.append(u2)
    print(f"New bus URLs to fetch details for: {len(to_scrape)} (skipped {skipped_by_reg} by reg_no)")

    results = []
    scraped = 0

    print("Step 2: Politely fetching bus details with 2 workers...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_to_url = {executor.submit(fetch_page, url): url for url in to_scrape}
        for i, future in enumerate(concurrent.futures.as_completed(future_to_url), 1):
            url = future_to_url[future]
            try:
                html = future.result()
                if html:
                    bus = parse_bus_page(html, url)
                    if bus and bus.get("bus_name") and bus.get("origin"):
                        results.append(bus)
                        scraped += 1
            except Exception:
                pass

            if i % 50 == 0 or i == len(to_scrape):
                print(f"[{i}/{len(to_scrape)}] Scraped: {scraped} buses", flush=True)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nDONE! Successfully saved {len(results)} new buses to {OUT_FILE}")
    if results:
        print("Sample 1:", json.dumps(results[0], ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
