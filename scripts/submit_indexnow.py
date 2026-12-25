#!/usr/bin/env python3
"""Submit priority and changed sitemap URLs to IndexNow (Bing / DuckDuckGo / Yandex)."""
import json
import sys
import urllib.request
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HOST = "busjatri.in"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

PRIORITY_URLS = [
    f"https://{HOST}/",
    f"https://{HOST}/bus-time-table/",
    f"https://{HOST}/kolkata-city-bus-timetable",
    f"https://{HOST}/bus-time-table/sbstc-buses",
    f"https://{HOST}/bus-time-table/wbtc-buses",
    f"https://{HOST}/bus-time-table/nbstc-buses",
    f"https://{HOST}/bus-time-table/shyamoli-paribahan-buses",
    f"https://{HOST}/bus-time-table/volvo-ac-buses",
    f"https://{HOST}/bus-time-table/raniganj-to-asansol",
    f"https://{HOST}/bus-time-table/asansol-to-raniganj",
    f"https://{HOST}/bus-time-table/esplanade-to-digha",
    f"https://{HOST}/bus-time-table/kolkata-to-digha",
    f"https://{HOST}/bus-time-table/esplanade-to-durgapur",
    f"https://{HOST}/bus-time-table/bankura-to-digha",
    f"https://{HOST}/guides/",
    f"https://{HOST}/about",
]


def find_key():
    for p in ROOT.glob("*.txt"):
        txt = p.read_text(encoding="utf-8", errors="ignore").strip()
        if len(txt) == 32 and txt == p.stem and all(c in "0123456789abcdef" for c in txt):
            return txt
    raise SystemExit("IndexNow key file (<32hex>.txt) not found in repo root")


def collect_urls(limit=1000):
    seen = set()
    out = []
    for u in PRIORITY_URLS:
        if u not in seen:
            seen.add(u)
            out.append(u)
    for sm in ("sitemap-popular.xml", "sitemap-extra.xml", "sitemap-city.xml", "sitemap-via.xml", "sitemap.xml"):
        p = ROOT / sm
        if not p.exists():
            continue
        tree = ET.fromstring(p.read_text(encoding="utf-8"))
        for loc in tree.findall(".//sm:loc", NS):
            u = (loc.text or "").strip()
            if u and u not in seen:
                seen.add(u)
                out.append(u)
                if len(out) >= limit:
                    return out
    return out


def submit(key, urls):
    payload = json.dumps({
        "host": HOST,
        "key": key,
        "keyLocation": f"https://{HOST}/{key}.txt",
        "urlList": urls,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "BusJatriBot/1.0 (+https://busjatri.in/)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status, resp.read().decode("utf-8", errors="ignore")


def main():
    dry = "--dry-run" in sys.argv
    key = find_key()
    urls = collect_urls(limit=2500)
    print(f"IndexNow key={key} urls={len(urls)} dry_run={dry}")
    if dry:
        return 0
    status, body = submit(key, urls)
    print(f"IndexNow response: HTTP {status} {body[:200]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
