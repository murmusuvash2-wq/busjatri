#!/usr/bin/env python3
"""District-by-district highway & stop coordinate cross-verification engine.

Identifies:
1. Corrupted / wrong-district pins in data/stop_coords.json on routes touching the target district
2. Bimodal homonyms (e.g., Bishnupur in Bankura vs South 24 Pgs) — preserved without clobbering
3. Unmapped stops whose route-neighbor centroid sits inside the target district

Cross-verifies every candidate across ArcGIS, Nominatim, GeoNames WB, and OSRM road snapping,
and requires strict corridor-neighbor proximity + triangle-detour consistency before accepting.

Usage:
  python3 scripts/geo/verify_district_stops.py --district bankura --dry-run
  python3 scripts/geo/verify_district_stops.py --district bankura --apply
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import difflib
import json
import math
import re
import ssl
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "busjatri_data.json"
SC_FILE = ROOT / "data" / "stop_coords.json"
GN_FILE = ROOT / "data-raw" / "geonames_wb.tsv"
OUT_DIR = ROOT / "data-raw"

WB_LAT = (21.3, 27.4)
WB_LON = (85.7, 90.0)

# 23 West Bengal Districts: (bbox lat_min, lat_max, lon_min, lon_max, seeds)
DISTRICTS = {
    "bankura": {
        "label": "Bankura",
        "bbox": (22.62, 23.66, 86.58, 87.76),
        "seeds": {
            "bankura", "bishnupur", "khatra", "chhatna", "taldangra", "indpur",
            "sonamukhi", "barjora", "mejia", "saltora", "ranibandh", "simlapal",
            "onda", "patrasayer", "kotulpur", "indas", "joypur", "raipur",
            "sarenga", "beliatore", "gangajalghati", "hirbandh", "jorehira",
        },
    },
    "purulia": {
        "label": "Purulia",
        "bbox": (22.70, 23.72, 85.80, 86.92),
        "seeds": {
            "purulia", "raghunathpur", "adra", "jhalda", "manbazar", "balarampur",
            "bandwan", "barabazar", "kashipur", "baghmundi", "hura", "puncha",
            "para", "santuri", "nituria", "arsha", "joypur-purulia",
        },
    },
    "paschim-bardhaman": {
        "label": "Paschim Bardhaman",
        "bbox": (23.42, 23.92, 86.78, 87.58),
        "seeds": {
            "durgapur", "durgapur-station", "durgapur-city-center", "asansol",
            "raniganj", "andal", "kanksa", "panagarh", "barakar", "chittaranjan",
            "neamatpur", "kult", "jamuria", "pandaveswar", "ukhra", "faridpur",
        },
    },
    "purba-bardhaman": {
        "label": "Purba Bardhaman",
        "bbox": (22.92, 23.82, 87.48, 88.42),
        "seeds": {
            "bardhaman", "barddhaman", "burdwan", "katwa", "kalna", "memari",
            "guskara", "budbud", "galsi", "khandaghosh", "seherabazar", "bhatar",
            "monteswar", "dainhat", "purbasthali", "jamalpur", "raina",
        },
    },
    "birbhum": {
        "label": "Birbhum",
        "bbox": (23.54, 24.58, 87.08, 88.06),
        "seeds": {
            "suri", "bolpur", "rampurhat", "sainthia", "dubrajpur", "nalhati",
            "tarapith", "illambazar", "ahmadpur", "labhpur", "murarai", "mayureswar",
            "khayrasole", "mohammad-bazar", "bakreswar",
        },
    },
    "paschim-medinipur": {
        "label": "Paschim Medinipur",
        "bbox": (21.75, 22.96, 86.75, 87.90),
        "seeds": {
            "medinipur", "midnapore", "kharagpur", "ghatal", "chandrakona",
            "garbeta", "garbetta", "salboni", "keshpur", "debra", "belda",
            "dantan", "narayangarh", "sabang", "pingla", "daspur", "khirpai",
        },
    },
    "jhargram": {
        "label": "Jhargram",
        "bbox": (21.85, 22.76, 86.56, 87.28),
        "seeds": {
            "jhargram", "gopiballavpur", "nayagram", "lalgarh", "belpahari",
            "binpur", "silda", "goaltore", "sankrail", "jamboni", "chilkigarh",
        },
    },
    "purba-medinipur": {
        "label": "Purba Medinipur",
        "bbox": (21.58, 22.48, 87.42, 88.20),
        "seeds": {
            "tamluk", "haldia", "contai", "kanthi", "digha", "egra", "panskura",
            "mecheda", "kolaghat", "nandigram", "ramnagar", "mandarmani", "bajkul",
            "mahishadal", "nandakumar", "patashpur", "bhagwanpur",
        },
    },
    "hooghly": {
        "label": "Hooghly",
        "bbox": (22.62, 23.22, 87.52, 88.48),
        "seeds": {
            "chinsurah", "serampore", "chandannagar", "arambagh", "tarakeswar",
            "uttarpara", "dankuni", "singur", "haripal", "dhaniakhali", "pandua",
            "mogra", "kamarpukur", "goghat", "champadanga", "khanakul", "konnagar",
        },
    },
    "howrah": {
        "label": "Howrah",
        "bbox": (22.22, 22.80, 87.84, 88.38),
        "seeds": {
            "howrah", "uluberia", "amta", "bagnan", "shyampur", "bally",
            "santragachi", "salap", "dhulagarh", "domjur", "udaynarayanpur",
            "jagatballavpur", "panchla", "gadiara",
        },
    },
    "kolkata": {
        "label": "Kolkata",
        "bbox": (22.44, 22.66, 88.24, 88.48),
        "seeds": {
            "kolkata", "esplanade", "babughat", "dharmatala", "sealdah",
            "karunamoyee", "garia", "tollygunge", "jadavpur", "shyambazar",
            "behala", "ballygunge", "ultadanga", "ruby", "kudghat", "bbd-bag",
        },
    },
    "north-24-parganas": {
        "label": "North 24 Parganas",
        "bbox": (22.42, 23.25, 88.32, 89.08),
        "seeds": {
            "barasat", "barrackpore", "basirhat", "bongaon", "habra", "madhyamgram",
            "dumdum", "airport-gate-1", "naihati", "khardah", "titagarh", "hasnabad",
            "baduria", "hingalganj", "sandeshkhali", "deganga", "bagdah",
        },
    },
    "south-24-parganas": {
        "label": "South 24 Parganas",
        "bbox": (21.52, 22.58, 88.02, 89.08),
        "seeds": {
            "baruipur", "canning", "diamond-harbour", "kakdwip", "namkhana",
            "bakkhali", "jaynagar", "gosaba", "basanti", "sonarpur", "amtala",
            "falta", "raidighi", "kulpi", "budge-budge", "patharpratima", "joka",
        },
    },
    "nadia": {
        "label": "Nadia",
        "bbox": (22.88, 24.16, 88.14, 88.85),
        "seeds": {
            "krishnanagar", "ranaghat", "kalyani", "nabadwip", "mayapur",
            "santipur", "chakdaha", "tehatta", "karimpur", "bethuadahari",
            "hanskhali", "kaliganj", "chapra", "nakashipara",
        },
    },
    "murshidabad": {
        "label": "Murshidabad",
        "bbox": (23.72, 24.88, 87.72, 88.72),
        "seeds": {
            "berhampore", "baharampur", "lalbagh", "jiaganj", "jangipur", "kandi",
            "beldanga", "domkal", "dhulian", "faraka", "farakka", "raghunathganj",
            "lalgola", "islampur-murshidabad", "khargram", "patikabari",
        },
    },
    "malda": {
        "label": "Malda",
        "bbox": (24.66, 25.55, 87.76, 88.50),
        "seeds": {
            "malda", "english-bazar", "chanchal", "gazole", "kaliachak",
            "harishchandrapur", "ratua", "manikchak", "old-malda", "samsi",
        },
    },
    "uttar-dinajpur": {
        "label": "Uttar Dinajpur",
        "bbox": (25.18, 26.50, 87.82, 88.56),
        "seeds": {
            "raiganj", "islampur", "kaliaganj", "dalkhola", "itahar", "chopra",
            "karandighi", "hemtabad", "goalpokhar",
        },
    },
    "dakshin-dinajpur": {
        "label": "Dakshin Dinajpur",
        "bbox": (25.15, 25.62, 88.14, 89.02),
        "seeds": {
            "balurghat", "gangarampur", "buniadpur", "tapan", "kumarganj",
            "hili", "kushmandi", "harirampur",
        },
    },
    "jalpaiguri": {
        "label": "Jalpaiguri",
        "bbox": (26.25, 27.02, 88.42, 89.15),
        "seeds": {
            "jalpaiguri", "malbazar", "dhupguri", "mainaguri", "maynaguri",
            "nagrakata", "banarhat", "rajganj", "chalsa", "lataguri",
        },
    },
    "alipurduar": {
        "label": "Alipurduar",
        "bbox": (26.35, 26.92, 89.02, 89.92),
        "seeds": {
            "alipurduar", "falakata", "jaigaon", "hasimara", "madarihat",
            "birpara", "kalchini", "kamakhyaguri", "kumargram", "boxirhat",
        },
    },
    "cooch-behar": {
        "label": "Cooch Behar",
        "bbox": (25.95, 26.58, 88.78, 89.88),
        "seeds": {
            "cooch-behar", "dinhata", "tufanganj", "mathabhanga", "mekhliganj",
            "haldibari", "sitalkuchi", "sitai", "pundibari", "ghoksadanga",
        },
    },
    "darjeeling": {
        "label": "Darjeeling",
        "bbox": (26.44, 27.22, 87.98, 88.70),
        "seeds": {
            "siliguri", "darjeeling", "kurseong", "mirik", "bagdogra",
            "naxalbari", "matigara", "phasidewa", "khoribari", "ghoom", "sukna",
        },
    },
    "kalimpong": {
        "label": "Kalimpong",
        "bbox": (26.86, 27.24, 88.40, 88.92),
        "seeds": {
            "kalimpong", "pedong", "algarah", "lava", "gorubathan", "teesta-bazar",
            "melli", "rambi",
        },
    },
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def ascii_fold(s):
    nf = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(ch for ch in nf if not unicodedata.combining(ch)).lower().strip()


def name_matches_addr(stop_name, addr, source=""):
    """Ensure geocoder result name actually resembles stop_name (blocks generic town/Bazar/district fallbacks)."""
    if source == "geonames":
        return True
    st = re.sub(r"\([^)]*\)", " ", ascii_fold(stop_name))
    st_core = re.sub(r"\b(bus stand|bus stop|terminus|depot|station|stn|bypass|more|bazar)\b", " ", st)
    st_core = re.sub(r"[^a-z0-9]+", "", st_core)
    st_full = re.sub(r"[^a-z0-9]+", "", st)
    if not st_core and st_full:
        st_core = st_full
    head = ascii_fold(str(addr or "").split(",")[0])
    head_clean = re.sub(r"[^a-z0-9]+", "", head)
    if not head_clean or head_clean in {"bazar", "more", "stand", "station", "bypass"}:
        return False
    # Exact substring or high fuzzy ratio against address head
    if st_core and (st_core in head_clean or (len(head_clean) >= 5 and head_clean in st_core)):
        return True
    r1 = difflib.SequenceMatcher(None, st_full, head_clean).ratio() if st_full else 0.0
    r2 = difflib.SequenceMatcher(None, st_core, head_clean).ratio() if st_core else 0.0
    return max(r1, r2) >= 0.68


def clean_query_name(name):
    s = re.sub(r"\([^)]*\)", " ", str(name or ""))
    s = re.sub(r"\b(bus stand|bus stop|terminus|depot|station|stn)\b", " ", s, flags=re.I)
    return re.sub(r"\s+", " ", s).strip()


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def in_wb(lat, lon):
    return WB_LAT[0] <= lat <= WB_LAT[1] and WB_LON[0] <= lon <= WB_LON[1]


def in_bbox(lat, lon, bbox, pad=0.0):
    return (bbox[0] - pad) <= lat <= (bbox[1] + pad) and (bbox[2] - pad) <= lon <= (bbox[3] + pad)


def median(vals):
    if not vals:
        return None
    s = sorted(vals)
    m = len(s)
    return s[m // 2] if m % 2 else 0.5 * (s[m // 2 - 1] + s[m // 2])


def load_geonames():
    rows = defaultdict(list)
    if not GN_FILE.exists():
        return rows
    for ln in GN_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
        cols = ln.split("\t")
        if len(cols) < 8:
            continue
        try:
            lat, lon = float(cols[4]), float(cols[5])
        except ValueError:
            continue
        for alias in [cols[1], cols[2]] + (cols[3].split(",") if cols[3] else []):
            k = slug(alias)
            if k:
                rows[k].append((lat, lon, cols[1], cols[7]))
    return rows


_SSL = ssl.create_default_context()
_SSL.check_hostname = False
_SSL.verify_mode = ssl.CERT_NONE


def http_json(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": "BusJatriCrossVerify/1.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=_SSL) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))


def query_arcgis(stop_name, hint_name, dist_label):
    cands = []
    q_stop = clean_query_name(stop_name)
    q1 = f"{q_stop}, {dist_label}, West Bengal"
    q2 = f"{q_stop}, {clean_query_name(hint_name)}, West Bengal"
    queries = [q1]
    if hint_name and slug(hint_name) != slug(dist_label):
        queries.append(q2)
    dist_low = dist_label.lower()
    stop_low = q_stop.lower()
    for idx, q in enumerate(queries):
        u = (
            "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
            "?f=json&countryCode=IND&maxLocations=4&SingleLine=" + urllib.parse.quote(q)
        )
        try:
            res = http_json(u, timeout=7).get("candidates", [])
            for c in res:
                loc = c.get("location") or {}
                score = float(c.get("score") or 0)
                addr = str(c.get("address") or "")
                addr_head = ascii_fold(addr.split(",")[0])
                # Reject generic district/state fallback centroids unless stop IS the district HQ
                if (addr_head in {dist_low, "west bengal", "paschim bangaal", "bengal"} and slug(stop_name) != slug(dist_label)):
                    continue
                if "y" in loc and "x" in loc and score >= 75:
                    lat, lon = float(loc["y"]), float(loc["x"])
                    if abs(lat - 23.139077) < 0.001 and abs(lon - 87.135791) < 0.001 and slug(stop_name) != "bankura":
                        continue
                    if in_wb(lat, lon) and name_matches_addr(stop_name, addr, "arcgis"):
                        cands.append({
                            "lat": lat, "lon": lon, "score": score,
                            "source": "arcgis", "addr": addr,
                        })
            if idx == 0 and any(c["score"] >= 88 for c in cands):
                break
        except Exception:
            pass
    return cands


_NOM_LOCK = threading.Lock()


def query_nominatim(stop_name, dist_label):
    cands = []
    q = f"{clean_query_name(stop_name)}, {dist_label}, West Bengal, India"
    u = (
        "https://nominatim.openstreetmap.org/search?format=json&limit=3&countrycodes=in"
        "&viewbox=85.7,27.4,90.0,21.3&bounded=1&q=" + urllib.parse.quote(q)
    )
    with _NOM_LOCK:
        try:
            res = http_json(u, timeout=6)
            for c in res:
                lat, lon = float(c["lat"]), float(c["lon"])
                d_addr = c.get("display_name", "")
                if in_wb(lat, lon) and name_matches_addr(stop_name, d_addr, "nominatim"):
                    cands.append({
                        "lat": lat, "lon": lon, "score": 82,
                        "source": "nominatim", "addr": d_addr,
                    })
            time.sleep(0.55)
        except Exception:
            pass
    return cands


def osrm_road_dist_km(lat, lon):
    u = f"https://router.project-osrm.org/nearest/v1/driving/{lon},{lat}"
    try:
        res = http_json(u, timeout=5)
        wp = (res.get("waypoints") or [None])[0]
        if wp and "distance" in wp:
            return float(wp["distance"]) / 1000.0
    except Exception:
        pass
    return None


def build_stop_occurrences(buses):
    """Pre-clean every bus sequence once so corridor analysis runs in O(total_stops) instead of O(N^2)."""
    occ = defaultdict(list)
    for b in buses:
        seq = [b.get("origin", "")] + [s.get("name", "") for s in (b.get("stoppages") or [])] + [b.get("destination", "")]
        clean_seq = []
        clean_slugs = []
        for x in seq:
            x = str(x or "").strip()
            sk = slug(x)
            if x and x != "—" and sk and (not clean_slugs or clean_slugs[-1] != sk):
                clean_seq.append(x)
                clean_slugs.append(sk)
        seen = set()
        for i, sk in enumerate(clean_slugs):
            if sk not in seen:
                seen.add(sk)
                occ[sk].append((clean_seq, clean_slugs, i))
    return occ


def analyze_stop_corridors(stop_key, stop_occ, coord_map):
    """Return neighbor midpoints, neighbor anchors, and detour diagnostics for a stop slug."""
    midpoints = []
    nearest_dists = []
    detours = []
    neighbor_hits = Counter()

    for clean_seq, clean_slugs, i in stop_occ.get(stop_key, ()):
        prev_c = next(((clean_seq[j], coord_map[clean_slugs[j]]) for j in range(i - 1, -1, -1) if clean_slugs[j] in coord_map and coord_map[clean_slugs[j]][2] != "low"), None)
        next_c = next(((clean_seq[j], coord_map[clean_slugs[j]]) for j in range(i + 1, len(clean_seq)) if clean_slugs[j] in coord_map and coord_map[clean_slugs[j]][2] != "low"), None)

        if prev_c and next_c:
            n0, c0 = prev_c
            n2, c2 = next_c
            d02 = haversine(c0[0], c0[1], c2[0], c2[1])
            if d02 <= 120:
                midpoints.append(((c0[0] + c2[0]) / 2.0, (c0[1] + c2[1]) / 2.0, c0, c2, d02))
                neighbor_hits[n0] += 1
                neighbor_hits[n2] += 1
                if stop_key in coord_map:
                    cs = coord_map[stop_key]
                    det = haversine(c0[0], c0[1], cs[0], cs[1]) + haversine(cs[0], cs[1], c2[0], c2[1]) - d02
                    detours.append(det)
        elif prev_c or next_c:
            nb_name, nc = prev_c or next_c
            neighbor_hits[nb_name] += 1
            if stop_key in coord_map:
                cs = coord_map[stop_key]
                nearest_dists.append(haversine(cs[0], cs[1], nc[0], nc[1]))
            midpoints.append((nc[0], nc[1], nc, nc, 0.0))

    if not midpoints:
        return None

    med_lat = median([m[0] for m in midpoints])
    med_lon = median([m[1] for m in midpoints])
    med_detour = median(detours) if detours else None
    good_rate = (sum(1 for x in detours if x <= 20) / len(detours)) if detours else 0.0
    bad_rate = (sum(1 for x in detours if x > 35) / len(detours)) if detours else 0.0

    return {
        "midpoints": midpoints,
        "med_lat": med_lat,
        "med_lon": med_lon,
        "detours": detours,
        "med_detour": med_detour,
        "good_rate": good_rate,
        "bad_rate": bad_rate,
        "nearest_dists": nearest_dists,
        "top_neighbor": neighbor_hits.most_common(1)[0][0] if neighbor_hits else "",
    }


def score_candidate(lat, lon, stats):
    dist_med = haversine(lat, lon, stats["med_lat"], stats["med_lon"])
    cand_detours = []
    for _, _, c0, c2, d02 in stats["midpoints"]:
        if d02 > 0:
            det = haversine(c0[0], c0[1], lat, lon) + haversine(lat, lon, c2[0], c2[1]) - d02
            cand_detours.append(det)
        else:
            cand_detours.append(haversine(c0[0], c0[1], lat, lon))
    med_det = median(cand_detours) if cand_detours else dist_med
    bad_rate = (sum(1 for x in cand_detours if x > 25) / len(cand_detours)) if cand_detours else 0.0
    return dist_med, med_det, bad_rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--district", required=True, choices=sorted(DISTRICTS.keys()))
    ap.add_argument("--apply", action="store_true", help="Write verified fixes to data/stop_coords.json")
    ap.add_argument("--dry-run", action="store_true", help="Preview only (default if --apply omitted)")
    ap.add_argument("--limit", type=int, default=80, help="Max missing/corrupted stops to geocode in one batch")
    ap.add_argument("--min-buses", type=int, default=3, help="Minimum bus count for missing stops")
    args = ap.parse_args()

    cfg = DISTRICTS[args.district]
    bbox = cfg["bbox"]
    seeds = cfg["seeds"]

    raw_data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    sc = json.loads(SC_FILE.read_text(encoding="utf-8"))
    gn = load_geonames()

    coord_map = {}
    for k, v in sc.items():
        if isinstance(v, dict) and "lat" in v and "lon" in v:
            coord_map[slug(k)] = (float(v["lat"]), float(v["lon"]), v.get("confidence", "medium"), k)

    # Select buses genuinely serving target district (require >=2 seeds OR valid median inside district bbox)
    dist_buses = []
    stop_counts = Counter()
    stop_disp = {}
    for b in raw_data["buses"]:
        all_n = [b.get("origin", "")] + [s.get("name", "") for s in (b.get("stoppages") or [])] + [b.get("destination", "")]
        seed_hits = {slug(x) for x in all_n if slug(x) in seeds}
        if not seed_hits:
            continue
        if len(seed_hits) == 1:
            # Verify this bus actually has stops near/in district bbox (prevents homonym leaks like South 24 Pgs 'Bishnupur')
            known_pts = [coord_map[slug(x)][:2] for x in all_n if slug(x) in coord_map]
            if known_pts:
                in_cnt = sum(1 for la, lo in known_pts if in_bbox(la, lo, bbox, pad=0.05))
                if in_cnt < 2 and slug(cfg["label"]) not in seed_hits:
                    continue
        dist_buses.append(b)
        for x in all_n:
            x = str(x or "").strip()
            k = slug(x)
            if x and x != "—" and k:
                stop_counts[k] += 1
                if k not in stop_disp or len(x) < len(stop_disp[k]):
                    stop_disp[k] = x

    print(f"=== District: {cfg['label']} | buses={len(dist_buses)} | unique stops={len(stop_counts)} ===", flush=True)
    all_occ = build_stop_occurrences(raw_data["buses"])
    stop_occ = build_stop_occurrences(dist_buses)

    corrupted = []
    homonyms = []
    missing = []

    for k, cnt in stop_counts.most_common():
        if cnt < 2:
            continue
        disp = stop_disp[k]
        stats = analyze_stop_corridors(k, stop_occ, coord_map)
        if not stats:
            continue
        if not in_bbox(stats["med_lat"], stats["med_lon"], bbox, pad=0.04):
            continue  # Stop's corridor center is in another district

        if k in coord_map:
            lat, lon, conf, sc_key = coord_map[k]
            # Never touch verified interstate endpoint cities (e.g. Delhi, Ranchi, Bokaro, Sasaram, Tata) with no WB detour bracket
            if not in_wb(lat, lon) and conf != "low" and not stats["detours"]:
                continue
            dist_to_med = haversine(lat, lon, stats["med_lat"], stats["med_lon"])
            is_local_bad = (
                not in_wb(lat, lon) or conf == "low"
                or (stats["detours"] and stats["med_detour"] > 45 and stats["good_rate"] < 0.15)
                or (not stats["detours"] and dist_to_med > 55)
            )
            if is_local_bad:
                # Global homonym & other-district guard: protect valid pins in other districts (e.g. Pandua Hooghly, Lalgola Murshidabad)
                gstats = analyze_stop_corridors(k, all_occ, coord_map)
                valid_glob = sum(1 for x in (gstats["detours"] if gstats else []) if x <= 25)
                if in_wb(lat, lon) and conf != "low" and gstats and (valid_glob >= 3 or (not in_bbox(lat, lon, bbox, pad=0.15) and gstats["good_rate"] >= 0.18 and valid_glob >= 2)):
                    homonyms.append((disp, k, cnt, sc_key, (lat, lon), gstats))
                else:
                    corrupted.append((disp, k, cnt, sc_key, (lat, lon, conf), stats))
            elif stats["detours"] and stats["good_rate"] >= 0.20 and stats["bad_rate"] >= 0.20:
                homonyms.append((disp, k, cnt, sc_key, (lat, lon), stats))
        elif cnt >= args.min_buses:
            missing.append((disp, k, cnt, None, None, stats))

    print(f"In-district audit => corrupted={len(corrupted)}, bimodal_homonyms={len(homonyms)}, missing(>={args.min_buses} buses)={len(missing)}")
    for item in corrupted[:15]:
        disp, k, cnt, sc_key, cur, st = item
        print(f"  [CORRUPTED] {disp} ({cnt} buses) cur=({cur[0]:.4f},{cur[1]:.4f},{cur[2]}) neighbor_med=({st['med_lat']:.4f},{st['med_lon']:.4f}) via {st['top_neighbor']} med_detour={st['med_detour']}")
    for item in homonyms[:10]:
        disp, k, cnt, sc_key, cur, st = item
        print(f"  [HOMONYM]   {disp} ({cnt} buses) good_rate={st['good_rate']:.0%} bad_rate={st['bad_rate']:.0%} kept=({cur[0]:.4f},{cur[1]:.4f})")

    queue = (corrupted + missing)[: args.limit]
    verified = []
    rejected = []

    def process_one(item):
        disp, k, cnt, sc_key, cur, st = item
        is_corr = cur is not None
        cands = []
        # 1. GeoNames WB
        for glat, glon, gname, gfcode in gn.get(k, []):
            if in_wb(glat, glon):
                cands.append({"lat": glat, "lon": glon, "score": 85, "source": "geonames", "addr": gname})
        # 2. ArcGIS
        cands.extend(query_arcgis(disp, st["top_neighbor"], cfg["label"]))
        # 3. Check best candidate before calling Nominatim (call Nominatim only if needed)
        best = None
        for c in cands:
            dmed, mdet, brate = score_candidate(c["lat"], c["lon"], st)
            if in_bbox(c["lat"], c["lon"], bbox, pad=0.10) and dmed <= 25 and mdet <= 20 and brate <= 0.20:
                rank_val = (brate * 100) + mdet - (c["score"] * 0.1)
                if best is None or rank_val < best[0]:
                    best = (rank_val, c, dmed, mdet, brate)

        if best is None:
            cands.extend(query_nominatim(disp, cfg["label"]))

        # Re-evaluate all candidates and check multi-source agreement
        valid_cands = []
        for c in cands:
            dmed, mdet, brate = score_candidate(c["lat"], c["lon"], st)
            if in_bbox(c["lat"], c["lon"], bbox, pad=0.12) and dmed <= 28 and mdet <= 22 and brate <= 0.25:
                valid_cands.append((c, dmed, mdet, brate))

        if not valid_cands:
            return ("rej", {"stop": disp, "buses": cnt, "kind": "corrupted" if is_corr else "missing", "neighbor": st["top_neighbor"]})

        # Sort by lowest bad_rate + lowest median detour
        valid_cands.sort(key=lambda x: (round(x[3], 2), x[2], -x[0]["score"]))
        chosen, dmed, mdet, brate = valid_cands[0]

        # Multi-source agreement within 4 km OR OSRM road check <= 2.5 km
        sources = {chosen["source"]}
        for other, _, _, _ in valid_cands[1:]:
            if other["source"] != chosen["source"] and haversine(chosen["lat"], chosen["lon"], other["lat"], other["lon"]) <= 4.0:
                sources.add(other["source"])

        road_km = osrm_road_dist_km(chosen["lat"], chosen["lon"])
        if len(sources) >= 2:
            conf = "high"
            final_score = 98
        elif (chosen["score"] >= 88 or (road_km is not None and road_km <= 2.5)) and dmed <= 20 and mdet <= 15:
            conf = "high"
            final_score = 92
        elif road_km is not None and road_km <= 3.5 and mdet <= 20:
            conf = "medium"
            final_score = 80
        else:
            return ("rej", {"stop": disp, "buses": cnt, "kind": "corrupted" if is_corr else "missing", "reason": f"weak verify dmed={dmed:.1f} mdet={mdet:.1f} road={road_km}"})

        target_key = sc_key or disp
        entry = {
            "stop": target_key,
            "buses": cnt,
            "kind": "corrupted_fixed" if is_corr else "missing_added",
            "old": [round(cur[0], 5), round(cur[1], 5), cur[2]] if is_corr else None,
            "new": {
                "lat": round(chosen["lat"], 6),
                "lon": round(chosen["lon"], 6),
                "confidence": conf,
                "score": final_score,
                "source": "+".join(sorted(sources)) + "-xverified",
            },
            "neighbor": st["top_neighbor"],
            "d_med_km": round(dmed, 2),
            "med_detour_km": round(mdet, 2),
            "road_snap_km": round(road_km, 2) if road_km is not None else None,
            "addr": chosen["addr"],
        }
        return ("ok", entry)

    with ThreadPoolExecutor(max_workers=5) as pool:
        for status, payload in pool.map(process_one, queue):
            if status == "ok":
                verified.append(payload)
                tag = "FIX" if payload["kind"] == "corrupted_fixed" else "ADD"
                print(f"  [{tag}] {payload['stop']} ({payload['buses']} buses) -> ({payload['new']['lat']}, {payload['new']['lon']}) src={payload['new']['source']} det={payload['med_detour_km']}km road={payload['road_snap_km']}km addr={payload['addr']}", flush=True)
            else:
                rejected.append(payload)

    audit_path = OUT_DIR / f"geo_audit_{args.district}.json"
    audit_payload = {
        "district": cfg["label"],
        "buses": len(dist_buses),
        "verified_count": len(verified),
        "rejected_count": len(rejected),
        "homonyms": [
            {"stop": h[0], "buses": h[2], "good_rate": round(h[5]["good_rate"], 2), "bad_rate": round(h[5]["bad_rate"], 2), "kept": [round(h[4][0], 5), round(h[4][1], 5)]}
            for h in homonyms
        ],
        "verified": verified,
        "rejected": rejected,
    }
    audit_path.write_text(json.dumps(audit_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Audit written: {audit_path} (verified={len(verified)}, rejected={len(rejected)})")

    if args.apply and verified:
        for e in verified:
            sc[e["stop"]] = e["new"]
        SC_FILE.write_text(json.dumps(sc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"APPLIED {len(verified)} verified pins to {SC_FILE}")
    elif verified:
        print("Dry-run complete. Re-run with --apply to write verified pins.")


if __name__ == "__main__":
    main()
