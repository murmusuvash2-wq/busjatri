#!/usr/bin/env python3
"""Batch-geocode top unmapped West Bengal bus stops via ArcGIS + verified base-name matching.

1. First checks if a stop variant (e.g. 'Bardhaman Station', 'Nababhat Bus Stand(Bardhaman)')
   cleanly resolves to an already high/med-confidence coordinate in data/stop_coords.json
   (strictly skipping bare generic words).
2. Queries ArcGIS World GeocodeServer (with WB extent, countryCode=IND, score >= 93)
   concurrently for the top unmapped stops ranked by bus frequency.
3. Rebuilds data/stop-points.json via scripts/build_stop_points.py.
"""
import concurrent.futures
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
COORDS_PATH = ROOT / "data" / "stop_coords.json"

WB_MIN_LAT, WB_MAX_LAT = 21.4, 27.3
WB_MIN_LON, WB_MAX_LON = 85.7, 89.9
STATE_CENTER = (22.9868, 87.8550)

ALIAS_SUFFIX_RE = re.compile(
    r"\s+(bus\s*stand|stand|more|mor|bypass|station|stn|depot|terminus|crossing|gate|bazar|bazaar|hat)\s*$",
    re.I,
)


def is_mapped(v):
    if isinstance(v, list) and len(v) >= 2:
        return True
    if isinstance(v, dict) and v.get("confidence") != "low" and v.get("lat") is not None:
        return True
    return False


def base_clean(name):
    s = re.sub(r"\([^)]*\)", " ", str(name or ""))
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\bBarddhaman\b", "Bardhaman", s, flags=re.I)
    s = re.sub(r"\bNawabhat\b", "Nababhat", s, flags=re.I)
    s = re.sub(r"\bCentre\b", "Center", s, flags=re.I)
    s = re.sub(r"\bChapadali\b", "Barasat", s, flags=re.I) if "barasat chapadali" in s.lower() else s
    return re.sub(r"\s+", " ", s).strip()


def try_local_alias(name, coords_low):
    # Only alias true stop-modifier variants when the exact town/stand coordinate exists
    s = base_clean(name)
    for cand in (s, ALIAS_SUFFIX_RE.sub("", s).strip()):
        if not cand or len(cand) < 4:
            continue
        hit = coords_low.get(cand.lower())
        if hit and is_mapped(hit):
            lat = hit[0] if isinstance(hit, list) else hit["lat"]
            lon = hit[1] if isinstance(hit, list) else hit["lon"]
            return {"lat": round(float(lat), 6), "lon": round(float(lon), 6), "confidence": "medium", "score": 90, "source": "variant-alias"}
    return None


def geocode_arcgis(name):
    q = base_clean(name)
    if not q or len(q) < 3:
        return None
    # Skip generic street/number fragments that geocode ambiguously
    if re.fullmatch(r"[\d\W]+", q) or len(q) <= 3:
        return None
    query = urllib.parse.quote(f"{q}, West Bengal, India")
    url = (
        f"https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
        f"?SingleLine={query}&countryCode=IND&searchExtent=85.7,21.4,89.9,27.3&maxLocations=3&f=json"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "BusJatri/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            d = json.loads(r.read().decode("utf-8", "ignore"))
    except Exception:
        return None
    cands = d.get("candidates") or []
    for c in cands:
        score = float(c.get("score") or 0)
        if score < 93:
            continue
        loc = c.get("location") or {}
        lat, lon = loc.get("y"), loc.get("x")
        if lat is None or lon is None:
            continue
        lat, lon = float(lat), float(lon)
        if not (WB_MIN_LAT <= lat <= WB_MAX_LAT and WB_MIN_LON <= lon <= WB_MAX_LON):
            continue
        # Reject generic West Bengal state centroid
        if abs(lat - STATE_CENTER[0]) < 0.03 and abs(lon - STATE_CENTER[1]) < 0.03:
            continue
        addr = str(c.get("address") or "")
        if "west bengal" not in addr.lower() and "kolkata" not in addr.lower():
            continue
        # Reject when ArcGIS merely matched "West Bengal, India" without the place name
        first_tok = q.lower().split()[0]
        if len(first_tok) >= 4 and first_tok[:4] not in addr.lower() and score < 98:
            continue
        return {
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "confidence": "high" if score >= 97 else "medium",
            "score": int(round(score)),
            "source": "arcgis",
        }
    return None


def main():
    max_queries = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    buses = json.loads(DATA_PATH.read_text(encoding="utf-8"))["buses"]
    coords = json.loads(COORDS_PATH.read_text(encoding="utf-8"))

    freq = Counter()
    for b in buses:
        for p in [b.get("origin", ""), b.get("destination", "")] + [s.get("name", "") for s in (b.get("stoppages") or [])]:
            p = (p or "").strip()
            if p:
                freq[p] += 1

    coords_low = {k.lower(): v for k, v in coords.items() if is_mapped(v)}

    # Step 1: Resolve clean variants offline
    alias_added = 0
    for name, _cnt in freq.most_common():
        if is_mapped(coords.get(name)):
            continue
        hit = try_local_alias(name, coords_low)
        if hit:
            coords[name] = hit
            coords_low[name.lower()] = hit
            alias_added += 1

    # Step 2: Top missing stops by bus count (>= 4 buses)
    todo = [name for name, cnt in freq.most_common() if cnt >= 4 and not is_mapped(coords.get(name))][:max_queries]
    print(f"Offline variants mapped: {alias_added} | Queuing ArcGIS queries: {len(todo)}")

    geo_added = 0
    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=14) as ex:
            futs = {ex.submit(geocode_arcgis, nm): nm for nm in todo}
            for fut in concurrent.futures.as_completed(futs):
                nm = futs[fut]
                res = fut.result()
                if res:
                    coords[nm] = res
                    geo_added += 1

    if alias_added or geo_added:
        COORDS_PATH.write_text(json.dumps(coords, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Total added: alias={alias_added}, arcgis={geo_added}, total stop_coords={len(coords)}")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_stop_points.py")], check=True)


if __name__ == "__main__":
    main()
