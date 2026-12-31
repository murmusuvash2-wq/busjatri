#!/usr/bin/env python3
"""Fetch only unscraped wbbus.in /bus/* pages from sitemap.xml, parse complete
bus metadata + stoppages, and save to data-raw/wbbus_new_20261231.json.
"""
import concurrent.futures
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "scrape"))
from scrape_wbbus_all import parse_bus_page

DATA_FILE = ROOT / "data" / "busjatri_data.json"
OUT_FILE = ROOT / "data-raw" / "wbbus_new_20261231.json"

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
            time.sleep(0.12)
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


def main():
    xml = fetch_text("https://wbbus.in/sitemap.xml")
    if not xml:
        raise RuntimeError("Failed to fetch wbbus.in sitemap.xml")
    bus_links = sorted(set(re.findall(r"<loc>(https://wbbus\.in/bus/[^<]+)</loc>", xml)))
    print(f"wbbus.in sitemap /bus/ URLs: {len(bus_links)}", flush=True)

    existing_data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    existing_urls = set()
    existing_regs = set()
    for b in existing_data.get("buses", []):
        u = (b.get("detail_url") or "").strip().rstrip("/")
        if u:
            existing_urls.add(u)
        reg = re.sub(r"[^A-Z0-9]", "", (b.get("reg_no") or "").upper())
        if reg and not reg.startswith("GOVTB"):
            existing_regs.add(reg)

    to_scrape = []
    skipped_reg = 0
    for u in bus_links:
        u2 = u.rstrip("/")
        if u2 in existing_urls:
            continue
        m_r = re.search(r"-((?:wb|jh|od|br|sk|as)\d+[a-z]*\d+)-", u2.lower())
        if m_r and m_r.group(1).upper() in existing_regs:
            skipped_reg += 1
            continue
        to_scrape.append(u2)

    print(f"New URLs to fetch: {len(to_scrape)} (skipped {skipped_reg} already-present by reg_no)", flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        fmap = {ex.submit(fetch_text, u): u for u in to_scrape}
        for i, fut in enumerate(concurrent.futures.as_completed(fmap), 1):
            url = fmap[fut]
            try:
                h = fut.result()
                if h:
                    b = parse_bus_page(h, url)
                    if b and b.get("bus_name") and b.get("origin") and b.get("destination"):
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
