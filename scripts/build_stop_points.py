#!/usr/bin/env python3
"""Clean corrupted stop coordinates, add verified highway hubs, and build compact data/stop-points.json.

Produces:
  data/stop_coords.json   (cleaned bad out-of-WB pins + verified missing highway stops)
  data/stop-points.json   ({"s": [[name, lat, lon, busCount], ...]}) for browser GPS & near-stop fallback
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "geo"))
import route_geo  # noqa: E402

DATA_FILE = ROOT / "data" / "busjatri_data.json"
SC_FILE = ROOT / "data" / "stop_coords.json"
HOMONYMS_FILE = ROOT / "data" / "stop_homonyms.json"
KTR_FILE = ROOT / "data" / "ktr_stop_coords.json"
OUT_FILE = ROOT / "data" / "stop-points.json"

WB_LAT = (21.3, 27.4)
WB_LON = (85.7, 90.0)

BAD_PINS = ("Belatikri", "Guptamoni", "Hematpur", "Katin", "Piyariganj", "Ramdiha")

VERIFIED_HIGHWAY_PINS = {
    "Salap": {"lat": 22.6042, "lon": 88.2456, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Muchipara": {"lat": 23.50516, "lon": 87.33849, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Airport Gate 3": {"lat": 22.65005, "lon": 88.43729, "confidence": "high", "score": 95, "source": "arcgis-verified"},
    "Hazra": {"lat": 22.52303, "lon": 88.35058, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Dhulagarh": {"lat": 22.58213, "lon": 88.1710, "confidence": "high", "score": 97, "source": "arcgis-verified"},
    "Shaktigarh": {"lat": 23.20898, "lon": 87.97337, "confidence": "high", "score": 98, "source": "arcgis-verified"},
    "Nimtouri": {"lat": 22.2692, "lon": 87.89179, "confidence": "high", "score": 97, "source": "arcgis-verified"},
    "Panskura": {"lat": 22.39259, "lon": 87.74277, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Andal More": {"lat": 23.5907, "lon": 87.2062, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Kanksa": {"lat": 23.4582, "lon": 87.4572, "confidence": "high", "score": 100, "source": "arcgis-verified"},
    "Paarashya": {"lat": 23.419717, "lon": 86.896934, "confidence": "high", "score": 96, "source": "arcgis-verified"},
}


def in_wb(lat, lon):
    return WB_LAT[0] <= lat <= WB_LAT[1] and WB_LON[0] <= lon <= WB_LON[1]


def main():
    sc = json.loads(SC_FILE.read_text(encoding="utf-8"))
    removed = []
    for k in BAD_PINS:
        src = str((sc[k] or {}).get("source", "")) if isinstance(sc.get(k), dict) else ""
        if k in sc and not (src.endswith("-xverified") or src.startswith("poly-")):
            sc.pop(k)
            removed.append(k)

    added = 0
    for k, v in VERIFIED_HIGHWAY_PINS.items():
        if sc.get(k) != v:
            sc[k] = v
            added += 1

    SC_FILE.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
    route_geo._COORDS_CACHE = None  # reload fresh stop_coords.json

    # Build low-confidence blocklist so unreliable pins don't mislead GPS/corridor fallback
    low_slugs = set()
    for k, v in sc.items():
        if isinstance(v, dict) and v.get("confidence") == "low":
            low_slugs.add(route_geo.slug(k))

    kt = json.loads(KTR_FILE.read_text(encoding="utf-8")) if KTR_FILE.exists() else {}
    kt_by_slug = {}
    for k, v in kt.items():
        if isinstance(v, dict) and v.get("lat") and (v.get("lon") or v.get("lng")):
            kt_by_slug[route_geo.slug(k)] = (float(v["lat"]), float(v.get("lon") or v.get("lng")))

    buses = json.loads(DATA_FILE.read_text(encoding="utf-8")).get("buses", [])
    freq = Counter()
    for b in buses:
        seen = set()
        for nm in [b.get("origin"), b.get("destination")] + [s.get("name") for s in (b.get("stoppages") or [])]:
            n = " ".join(str(nm or "").split())
            if n and n not in seen:
                seen.add(n)
                freq[n] += 1

    points = []
    for name, count in freq.most_common():
        sk = route_geo.slug(name)
        if sk in low_slugs:
            continue
        ll = kt_by_slug.get(sk) or route_geo.get_stop_coords(name)
        if not ll:
            continue
        lat, lon = float(ll[0]), float(ll[1])
        if not in_wb(lat, lon):
            continue
        points.append([name, round(lat, 4), round(lon, 4), int(count)])

    # Append secondary verified homonym locations (>= 15 km from primary) AFTER primary entries
    # so byKey[name] stays locked to dominant corridor while GPS search sees all locations.
    hom_added = 0
    if HOMONYMS_FILE.exists():
        hom = json.loads(HOMONYMS_FILE.read_text(encoding="utf-8"))
        prim_coords = {route_geo.slug(p[0]): (p[1], p[2]) for p in points}
        for name, sec_list in hom.items():
            sk = route_geo.slug(name)
            if sk in low_slugs or sk not in prim_coords:
                continue
            p_lat, p_lon = prim_coords[sk]
            for h in (sec_list or []):
                h_lat, h_lon = float(h.get("lat", 0)), float(h.get("lon", 0))
                if not in_wb(h_lat, h_lon):
                    continue
                if ((h_lat - p_lat) * 111.0) ** 2 + ((h_lon - p_lon) * 102.0) ** 2 < 225.0:
                    continue
                points.append([name, round(h_lat, 4), round(h_lon, 4), int(h.get("buses") or 2)])
                hom_added += 1

    OUT_FILE.write_text(json.dumps({"s": points}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Cleaned bad pins: {removed} | Verified pins upserted: {added} | Homonyms added: {hom_added}")
    print(f"Built {OUT_FILE.name}: {len(points)} WB active stops ({OUT_FILE.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
