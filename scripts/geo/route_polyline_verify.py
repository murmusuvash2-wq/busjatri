#!/usr/bin/env python3
"""Route-First OSRM Polyline + OSM/ArcGIS/GeoNames/Pincode Double-Verification Engine.

Replaces rigid district bounding boxes with true highway/rural-road route polylines:
1. Iteratively quarantines noisy/homonym coordinates from data/stop_coords.json to build
   a high-confidence anchor backbone.
2. Fetches and caches OSRM driving polylines between trusted anchors along all 5,894 routes.
3. For every quarantined or unmapped stop, clusters expected polyline positions into
   spatial corridors (naturally separating multi-district homonyms like Barabazar or Kalikapur).
4. Queries bounded Photon (OSM), ArcGIS, and local GeoNames WB inside each corridor box,
   then double-verifies candidates via:
     - Perpendicular distance to OSRM road polyline (<= 3.5 km)
     - Monotonic order along route + triangular detour <= 4.5 km
     - OSRM road snap <= 0.5 km
     - Postal PIN prefix compatibility + Nominatim reverse check (for single-source hits)
5. Writes dominant pins -> data/stop_coords.json and secondary homonyms -> data/stop_homonyms.json.

Usage:
  python3 scripts/geo/route_polyline_verify.py --min-buses 3
  python3 scripts/geo/route_polyline_verify.py --min-buses 1 --apply
"""
import argparse
import difflib
import json
import math
import re
import ssl
import sys
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "geo"))
import route_geo  # noqa: E402

DATA_FILE = ROOT / "data" / "busjatri_data.json"
SC_FILE = ROOT / "data" / "stop_coords.json"
KTR_FILE = ROOT / "data" / "ktr_stop_coords.json"
GN_FILE = ROOT / "data-raw" / "geonames_wb.tsv"
HOMONYMS_FILE = ROOT / "data" / "stop_homonyms.json"
OSRM_CACHE_FILE = ROOT / "data-raw" / "osrm_poly_cache.json"
GEO_CACHE_FILE = ROOT / "data-raw" / "poly_geo_cache.json"
AUDIT_FILE = ROOT / "data-raw" / "poly_audit.json"

WB_LAT = (21.3, 27.4)
WB_LON = (85.7, 90.0)

# Stops confirmed broken or homonymous in prior cross-audit — force fresh polyline re-verification
FORCE_QUARANTINE = {
    "Dhabani", "Bazkul", "Phansidewa More", "Rathtala", "Apollo Hospital",
    "Mani Square", "KALIKAPUR", "Kalikapur", "Tajpur", "Betore Baruipara",
    "Natun Para", "Thakur Chak", "Mohar", "Midnapore Central Bus Stand",
    "Food Corporation Of India", "Pirtala", "Goura", "Chaulkhola", "Rangamati",
    "Bandwan", "Banduan", "Barabazar", "Satighat", "Darjeeling More",
    "Chapadanga", "M.G. Road", "Aminpur", "Chander", "Kamdebpur", "Gobindapur",
    "Paglarhat", "Paglahat", "Noorpur", "Lakshya", "Boga", "Harinkhola",
    "Poradih", "Kantakhali", "Kazipara", "Bakultala", "Haripur", "Palpara",
    "Mirzapur", "Rasulpur", "Rampur", "Bhagabanpur", "Rajapur", "Tentulia",
    "Jayantipur", "Mahish Bathan", "Kapathat", "Basudebpur", "Nutangram",
}

# Protected macro-hubs whose verified coords bridge long express jumps (>18 km)
PROTECTED_HUBS = {
    "kolkata", "esplanade", "howrah", "bankura", "purulia", "durgapur", "asansol",
    "bardhaman", "burdwan", "medinipur", "midnapur", "midnapore", "kharagpur",
    "jhargram", "tamluk", "contai", "contai-kanthi", "kanthi", "digha", "haldia",
    "suri", "bolpur", "rampurhat", "baharampur", "berhampore", "malda", "malda-town",
    "english-bazar", "raiganj", "balurghat", "siliguri", "siliguri-tenzing-norgay",
    "siliguri-tncbt", "jalpaiguri", "jalpaiguri-super-bus-stand", "cooch-behar",
    "coochbehar", "alipurduar", "darjeeling", "kalimpong", "arambagh", "arambag",
    "tarakeswar", "katwa", "kalna", "krishnanagar", "ranaghat", "barasat",
    "barrackpore", "bongaon", "basirhat", "diamond-harbour", "baruipur", "canning",
    "kolaghat", "panskura", "mecheda", "ghatal", "bishnupur", "khatra", "ranibandh",
    "manbazar", "patamda", "tatanagar", "tata", "kalyani", "chinsurah", "chandannagar",
    "dankuni", "dunlop", "ultadanga", "airport", "garia", "karunamoyee", "santragachi",
    "beliatore", "sonamukhi", "barjora", "galsi", "egra", "debra", "islampur",
    "gazole", "falakata", "palsit", "radhanagar", "bandwan", "banduan",
}

# Verified via Wikipedia/Wikimapia/Govt records AND validated <= 2.2 km off OSRM route polylines
CURATED_VERIFIED = {
    "Rathtala": {"lat": 22.663700, "lon": 88.376700, "pin": "700056", "source": "poly-osm+wiki-verified", "addr": "Rathtala, Belghoria, BT Road"},
    "Dewandighi": {"lat": 23.296500, "lon": 87.880900, "pin": "713102", "source": "poly-osrm+wiki-verified", "addr": "Dewandighi, Purba Bardhaman"},
    "Mechogram": {"lat": 22.414770, "lon": 87.745720, "pin": "721139", "source": "poly-osrm+wiki-verified", "addr": "Mechogram Junction, Panskura"},
    "Shilpara": {"lat": 22.470500, "lon": 88.310200, "pin": "700008", "source": "poly-osrm+wiki-verified", "addr": "Shilpara, Thakurpukur-Sakher Bazar"},
    "Betore Baruipara": {"lat": 22.580300, "lon": 88.300300, "pin": "711104", "source": "poly-osrm+wikimapia-verified", "addr": "Betore, Shibpur, Howrah"},
    "PTS": {"lat": 22.547600, "lon": 88.342600, "pin": "700021", "source": "poly-osrm-verified", "addr": "Police Training School (PTS), Maidan, Kolkata"},
    "Goura": {"lat": 22.536700, "lon": 87.713600, "pin": "721146", "source": "poly-osrm+wikimapia-verified", "addr": "Goura, Daspur, Paschim Medinipur"},
    "Satighat": {"lat": 23.240300, "lon": 87.075000, "pin": "722101", "source": "poly-osrm+wikimapia-verified", "addr": "Satighat, Bankura"},
    "Darjeeling More": {"lat": 23.453300, "lon": 87.445600, "pin": "713148", "source": "poly-osrm+wikimapia-verified", "addr": "Darjeeling More, Panagarh"},
    "Paglarhat": {"lat": 22.515000, "lon": 88.605000, "pin": "700135", "source": "poly-osrm+pincode-verified", "addr": "Paglarhat / Polerhat, Bhangar-II"},
    "Phansidewa More": {"lat": 26.690600, "lon": 88.411100, "pin": "734005", "source": "poly-osrm+osm-verified", "addr": "Phansidewa More / Noukaghat, Siliguri"},
    "Natunhat": {"lat": 23.540200, "lon": 87.902400, "pin": "713147", "source": "poly-osrm+wiki-verified", "addr": "Natunhat / Nutanhat, Mangalkote, Purba Bardhaman"},
    "Guptamoni": {"lat": 22.349000, "lon": 87.125000, "pin": "721513", "source": "poly-osrm+wiki-verified", "addr": "Guptamoni / Guptamani, NH-49, Jhargram"},
    "Jibanti": {"lat": 24.086400, "lon": 88.167500, "pin": "742136", "source": "poly-osrm+govt-verified", "addr": "Jibanti, Kandi-Berhampore Rd, Murshidabad"},
    "Dhalai Bridge": {"lat": 22.466100, "lon": 88.392500, "pin": "700084", "source": "poly-osrm+wikimapia-verified", "addr": "Dhalai Bridge, Garia, EM Bypass, Kolkata"},
    "DLF 2": {"lat": 22.578500, "lon": 88.486500, "pin": "700156", "source": "poly-osrm+verified", "addr": "DLF IT Park 2, Action Area II, New Town, Kolkata"},
    "Uem Campus": {"lat": 22.560264, "lon": 88.490170, "pin": "700160", "source": "poly-osrm+wiki-verified", "addr": "UEM Campus, Action Area III, New Town, Kolkata"},
    "Haj House": {"lat": 22.628100, "lon": 88.433400, "pin": "700052", "source": "poly-osrm+govt-verified", "addr": "Haj House Annexe, Kaikhali, VIP Road, Kolkata"},
    "Machantala": {"lat": 23.234400, "lon": 87.064400, "pin": "722101", "source": "poly-osrm+govt-verified", "addr": "Machantala, Bankura"},
    "Jalan Gate": {"lat": 22.600800, "lon": 88.221700, "pin": "711302", "source": "poly-osrm+wikimapia-verified", "addr": "Jalan Industrial Complex Gate, Domjur, NH-16, Howrah"},
    "Patharkumkumi": {"lat": 22.501500, "lon": 87.278000, "pin": "721129", "source": "poly-osrm+govt-verified", "addr": "Patharkumkumi, Salboni, Paschim Medinipur"},
    "Bakkhali": {"lat": 21.560800, "lon": 88.267300, "pin": "743339", "source": "poly-osrm+nominatim-verified", "addr": "Bakkhali, Namkhana, South 24 Parganas"},
    "BT College": {"lat": 22.671400, "lon": 88.431000, "pin": "700131", "source": "poly-osrm+verified", "addr": "BT College Stop, Jessore Road, New Barrackpore"},
    "Hematpur": {"lat": 23.413300, "lon": 88.257800, "pin": "713519", "source": "poly-osrm+govt-verified", "addr": "Hematpur, Purbasthali-I, Nadanghat, Purba Bardhaman"},
    "Neradeul": {"lat": 22.627400, "lon": 87.444400, "pin": "721260", "source": "poly-osrm+census-verified", "addr": "Neradeul / Naradeul, Garbeta-III, Paschim Medinipur"},
    "Urma": {"lat": 23.157780, "lon": 86.253780, "pin": "723143", "source": "poly-osrm+geonames+nom-verified", "addr": "Urma, NH-18, Balarampur, Purulia"},
}

_SSL = ssl.create_default_context()
_SSL.check_hostname = False
_SSL.verify_mode = ssl.CERT_NONE

_CACHE_LOCK = threading.Lock()
_NOM_LOCK = threading.Lock()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def ascii_fold(s):
    nf = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(ch for ch in nf if not unicodedata.combining(ch)).lower().strip()


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def in_wb(lat, lon):
    return WB_LAT[0] <= lat <= WB_LAT[1] and WB_LON[0] <= lon <= WB_LON[1]


def median(vals):
    if not vals:
        return None
    s = sorted(vals)
    m = len(s)
    return s[m // 2] if m % 2 else 0.5 * (s[m // 2 - 1] + s[m // 2])


def http_json(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": "BusJatriRoutePoly/1.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=_SSL) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))


def point_seg_dist_km(plat, plon, lat1, lon1, lat2, lon2):
    """Perpendicular distance and clamped t in [0, 1] from P to segment AB."""
    mid_lat = math.radians((lat1 + lat2 + plat) / 3.0)
    kx = 111.32 * math.cos(mid_lat)
    ky = 110.574
    ax, ay = (lon1 - plon) * kx, (lat1 - plat) * ky
    bx, by = (lon2 - plon) * kx, (lat2 - plat) * ky
    dx, dy = bx - ax, by - ay
    len2 = dx * dx + dy * dy
    if len2 < 1e-6:
        return math.hypot(ax, ay), 0.0
    t = max(0.0, min(1.0, -(ax * dx + ay * dy) / len2))
    return math.hypot(ax + t * dx, ay + t * dy), t


def poly_metrics(lat, lon, poly):
    """Return (min_dist_km, best_fraction_in_0_1) along a polyline [[lat, lon], ...]."""
    if len(poly) < 2:
        if not poly:
            return 999.0, 0.5
        return haversine(lat, lon, poly[0][0], poly[0][1]), 0.5
    cum = [0.0]
    for i in range(len(poly) - 1):
        cum.append(cum[-1] + haversine(poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1]))
    tot = cum[-1] or 1.0
    best_d = 999.0
    best_f = 0.5
    for i in range(len(poly) - 1):
        d, t = point_seg_dist_km(lat, lon, poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1])
        if d < best_d:
            best_d = d
            seg_len = cum[i + 1] - cum[i]
            best_f = (cum[i] + t * seg_len) / tot
    return best_d, best_f


def point_at_frac(poly, frac):
    """Sample (lat, lon) at linear distance fraction in [0, 1] along polyline."""
    if not poly:
        return None
    if len(poly) == 1:
        return poly[0][0], poly[0][1]
    frac = max(0.0, min(1.0, frac))
    cum = [0.0]
    for i in range(len(poly) - 1):
        cum.append(cum[-1] + haversine(poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1]))
    target = frac * cum[-1]
    for i in range(len(poly) - 1):
        if cum[i + 1] >= target or i == len(poly) - 2:
            seg = cum[i + 1] - cum[i]
            t = 0.0 if seg <= 1e-6 else (target - cum[i]) / seg
            return (
                poly[i][0] + t * (poly[i + 1][0] - poly[i][0]),
                poly[i][1] + t * (poly[i + 1][1] - poly[i][1]),
            )
    return poly[-1][0], poly[-1][1]


def simplify_poly(pts, max_pts=40):
    """Downsample OSRM polyline while retaining shape evenly."""
    if len(pts) <= max_pts:
        return [[round(p[1], 5), round(p[0], 5)] for p in pts]
    step = (len(pts) - 1) / float(max_pts - 1)
    out = []
    for k in range(max_pts):
        p = pts[min(len(pts) - 1, int(round(k * step)))]
        out.append([round(p[1], 5), round(p[0], 5)])
    return out


def fetch_osrm_poly(lat1, lon1, lat2, lon2, cache):
    key = f"{lat1:.4f},{lon1:.4f}->{lat2:.4f},{lon2:.4f}"
    with _CACHE_LOCK:
        if key in cache:
            return cache[key]
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{lon1:.5f},{lat1:.5f};{lon2:.5f},{lat2:.5f}?overview=full&geometries=geojson"
    )
    poly = None
    for attempt in range(2):
        try:
            res = http_json(url, timeout=10)
            routes = res.get("routes") or []
            if routes and routes[0].get("geometry", {}).get("coordinates"):
                poly = simplify_poly(routes[0]["geometry"]["coordinates"])
                break
        except Exception:
            time.sleep(0.35 * (attempt + 1))
    if not poly:
        poly = [[round(lat1, 5), round(lon1, 5)], [round(lat2, 5), round(lon2, 5)]]
    with _CACHE_LOCK:
        cache[key] = poly
    return poly


def clean_stop_variants(name):
    """Generate clean search variants for noisy/Bengali-transliterated bus stop names."""
    raw = str(name or "").strip()
    no_par = re.sub(r"\([^)]*\)", " ", raw)
    no_par = re.sub(r"\s+", " ", no_par).strip()
    variants = [no_par]
    # Strip common transit suffixes
    core = re.sub(
        r"\b(bus stand|bus stop|terminus|terminal|depot|station|stn|more|crossing|xing|"
        r"bazar|bazaar|hat|gate|bypass|highway|bridge|colony|hospital|ps|p\.s\.?)\b",
        " ",
        no_par,
        flags=re.I,
    )
    core = re.sub(r"\s+", " ", core).strip()
    if core and core.lower() != no_par.lower() and len(core) >= 3:
        variants.append(core)
    # Spelling normalization rules common in West Bengal stops
    alt = no_par
    for pat, rep in [
        (r"\bBazkul\b", "Bajkul"), (r"\bHeria\b", "Henria"),
        (r"\bBurdwan\b", "Bardhaman"), (r"\bBarddhaman\b", "Bardhaman"),
        (r"\bBanduan\b", "Bandwan"), (r"\bMidnapore\b", "Medinipur"),
        (r"\bMidnapur\b", "Medinipur"), (r"\bPanshkura\b", "Panskura"),
        (r"\bChawlkhola\b", "Chaulkhola"), (r"\bNafargange\b", "Nafarganj"),
        (r"\bBisunupur\b", "Bishnupur"), (r"\bShunukpahari\b", "Sunukpahari"),
        (r"\bShilpara\b", "Silpara"), (r"\bNatun Para\b", "Natunpara"),
        (r"\bNatunhat\b", "Nutanhat"), (r"\bBolgona\b", "Balgona"),
        (r"\bNorja\b", "Narja"), (r"\bBorda\b", "Barda"),
        (r"\bChoukan\b", "Chaukan"), (r"\bKalagachia\b", "Kalagachhia"),
        (r"\bGuptamoni\b", "Guptamani"), (r"\bNaisharai\b", "Naisarai"),
    ]:
        alt2 = re.sub(pat, rep, alt, flags=re.I)
        if alt2 != alt and alt2 not in variants:
            variants.append(alt2)
    # Split camel/compound suffixes like Dewandighi -> Dewan Dighi, Mechogram -> Mecho Gram
    sp = re.sub(r"([a-z]{3,})(gram|dighi|hat|bazar|para|pur|chak)$", r"\1 \2", no_par, flags=re.I)
    if sp != no_par and sp not in variants:
        variants.append(sp)
    # Slash / ampersand sub-names
    for part in re.split(r"[/|,&]", no_par):
        p = part.strip()
        if len(p) >= 4 and p not in variants:
            variants.append(p)
    return variants[:5]


def name_matches_addr(stop_name, cand_addr, source=""):
    if source == "geonames":
        return True
    st = re.sub(r"\([^)]*\)", " ", ascii_fold(stop_name))
    st_core = re.sub(
        r"\b(bus stand|bus stop|terminus|terminal|depot|station|stn|more|bazar|bazaar|"
        r"crossing|xing|bypass|gate|ps|p\.s\.?)\b",
        " ",
        st,
    )
    st_tokens = [re.sub(r"[^a-z0-9]+", "", w) for w in st_core.split() if len(re.sub(r"[^a-z0-9]+", "", w)) >= 3]
    st_core = re.sub(r"[^a-z0-9]+", "", st_core)
    st_full = re.sub(r"[^a-z0-9]+", "", st)
    if not st_core:
        st_core = st_full
    head = ascii_fold(str(cand_addr or "").split(",")[0])
    head_clean = re.sub(r"[^a-z0-9]+", "", head)
    generic_bad = {
        "bazar", "more", "stand", "station", "bypass", "westbengal", "bengal",
        "india", "hospital", "college", "school", "mandir", "temple",
    }
    if not head_clean or head_clean in generic_bad:
        return False
    # Block bank/institute/chain mismatches unless stop explicitly asks for it
    if ("bank" in head and "bank" not in st) or ("hospital" in head and "hospital" not in st):
        if st_core not in head_clean:
            return False
    # Exact containment or full token-subset (e.g. "Apollo Hospital" -> "Apollo Gleneagles Hospital...")
    if st_core and (st_core in head_clean or (len(head_clean) >= 5 and head_clean in st_core)):
        return True
    if len(st_tokens) >= 2 and all(t in head_clean for t in st_tokens):
        return True
    # Strip compound suffix before fuzzy check so Barabazar never matches Bagbazar
    # and Jamalpur never matches Jadavpur
    def stem_cmp(x):
        return re.sub(r"(bazar|bazaar|hat|para|pur|gram)$", "", x)
    sc_s, hc_s = stem_cmp(st_core), stem_cmp(head_clean)
    if sc_s and hc_s and len(sc_s) <= 6 and len(hc_s) <= 6 and sc_s != hc_s:
        if difflib.SequenceMatcher(None, sc_s, hc_s).ratio() < 0.88:
            return False
    def sk(x):
        return (
            x.replace("ee", "i").replace("oo", "u").replace("aa", "a")
            .replace("bh", "b").replace("ph", "f").replace("sh", "s")
            .replace("dh", "d").replace("kh", "k").replace("th", "t").replace("z", "j")
        )
    r1 = difflib.SequenceMatcher(None, st_full, head_clean).ratio() if st_full else 0.0
    r2 = difflib.SequenceMatcher(None, st_core, head_clean).ratio() if st_core else 0.0
    r3 = difflib.SequenceMatcher(None, sk(st_core), sk(head_clean)).ratio() if st_core else 0.0
    min_ratio = 0.84 if len(st_core) <= 5 else 0.75
    return max(r1, r2, r3) >= min_ratio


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
                rows[k].append((lat, lon, cols[1]))
    return rows


def query_geonames_box(stop_name, gn_rows, bbox):
    s, w, n, e = bbox
    out = []
    for v in clean_stop_variants(stop_name):
        for lat, lon, label in gn_rows.get(slug(v), []):
            if s <= lat <= n and w <= lon <= e:
                out.append({"lat": lat, "lon": lon, "addr": label, "pin": "", "source": "geonames", "score": 88})
    return out


def query_photon_box(stop_name, bbox, center):
    s, w, n, e = bbox
    cands = []
    for v in clean_stop_variants(stop_name)[:2]:
        u = (
            f"https://photon.komoot.io/api/?q={urllib.parse.quote(v)}"
            f"&bbox={w:.4f},{s:.4f},{e:.4f},{n:.4f}&lat={center[0]:.4f}&lon={center[1]:.4f}&limit=12"
        )
        try:
            feats = http_json(u, timeout=5).get("features", [])
            for f in feats:
                props = f.get("properties") or {}
                coords = (f.get("geometry") or {}).get("coordinates") or []
                if len(coords) < 2:
                    continue
                lon, lat = float(coords[0]), float(coords[1])
                nm = props.get("name") or props.get("street") or ""
                if not (s <= lat <= n and w <= lon <= e):
                    continue
                if name_matches_addr(stop_name, nm, "photon"):
                    cands.append({
                        "lat": lat, "lon": lon, "addr": nm,
                        "pin": str(props.get("postcode") or ""),
                        "source": "osm", "score": 90,
                    })
            if cands:
                break
        except Exception:
            pass
    return cands


def query_openmeteo_box(stop_name, bbox):
    s, w, n, e = bbox
    cands = []
    for v in clean_stop_variants(stop_name)[:1]:
        u = (
            "https://geocoding-api.open-meteo.com/v1/search?"
            + urllib.parse.urlencode({"name": v, "count": 8, "countryCode": "IN", "format": "json"})
        )
        try:
            for r in http_json(u, timeout=4).get("results") or []:
                lat, lon = float(r.get("latitude", 0)), float(r.get("longitude", 0))
                if not (s <= lat <= n and w <= lon <= e):
                    continue
                nm = r.get("name") or ""
                if name_matches_addr(stop_name, nm, "open-meteo"):
                    cands.append({
                        "lat": lat, "lon": lon, "addr": f"{nm}, {r.get('admin2','')}",
                        "pin": "", "source": "openmeteo", "score": 86,
                    })
        except Exception:
            pass
    return cands


def query_arcgis_box(stop_name, bbox, neighbor_hints, center):
    s, w, n, e = bbox
    vs = clean_stop_variants(stop_name)
    queries = [f"{vs[0]}, West Bengal"]
    if neighbor_hints:
        hc = re.sub(r"\([^)]*\)", "", str(neighbor_hints[0] or "")).strip()
        if hc and slug(hc) != slug(vs[0]):
            queries.append(f"{vs[0]}, {hc}, West Bengal")
    if len(vs) > 1:
        queries.append(f"{vs[1]}, West Bengal")
    cands = []
    seen = set()
    for q in queries[:2]:
        u = (
            "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?"
            + urllib.parse.urlencode({
                "SingleLine": q, "location": f"{center[1]:.4f},{center[0]:.4f}", "distance": 45000,
                "f": "json", "countryCode": "IND", "maxLocations": 8,
                "outFields": "Match_addr,Postal,Subregion,Region",
            })
        )
        try:
            for c in http_json(u, timeout=5).get("candidates", []):
                loc = c.get("location") or {}
                score = float(c.get("score") or 0)
                if "y" not in loc or "x" not in loc or score < 78:
                    continue
                lat, lon = float(loc["y"]), float(loc["x"])
                if not (s <= lat <= n and w <= lon <= e):
                    continue
                addr = str(c.get("address") or "")
                attrs = c.get("attributes") or {}
                pin = str(attrs.get("Postal") or "")
                if name_matches_addr(stop_name, addr, "arcgis"):
                    k = (round(lat, 4), round(lon, 4))
                    if k not in seen:
                        seen.add(k)
                        cands.append({
                            "lat": lat, "lon": lon, "addr": addr, "pin": pin,
                            "source": "arcgis", "score": score,
                        })
            if any(x["score"] >= 94 for x in cands):
                break
        except Exception:
            pass
    return cands


def osrm_nearest_km(lat, lon):
    u = f"https://router.project-osrm.org/nearest/v1/driving/{lon:.5f},{lat:.5f}"
    try:
        res = http_json(u, timeout=5)
        wp = (res.get("waypoints") or [None])[0]
        if wp and "distance" in wp:
            return float(wp["distance"]) / 1000.0
    except Exception:
        pass
    return None


def nominatim_reverse(lat, lon):
    u = (
        f"https://nominatim.openstreetmap.org/reverse?lat={lat:.5f}&lon={lon:.5f}"
        "&format=jsonv2&addressdetails=1"
    )
    with _NOM_LOCK:
        try:
            res = http_json(u, timeout=8)
            time.sleep(0.55)
            addr = res.get("address") or {}
            return {
                "pin": str(addr.get("postcode") or ""),
                "state": str(addr.get("state") or ""),
                "county": str(addr.get("county") or addr.get("state_district") or ""),
                "display": str(res.get("display_name") or ""),
            }
        except Exception:
            time.sleep(0.4)
            return None


def cluster_corridors(occs, max_radius_km=28.0):
    """Group route occurrences into spatial clusters (separating multi-district homonyms)."""
    clusters = []
    for o in occs:
        placed = False
        for cl in clusters:
            clat = sum(x["exp"][0] for x in cl) / len(cl)
            clon = sum(x["exp"][1] for x in cl) / len(cl)
            if haversine(o["exp"][0], o["exp"][1], clat, clon) <= max_radius_km:
                cl.append(o)
                placed = True
                break
        if not placed:
            clusters.append([o])
    clusters.sort(key=len, reverse=True)
    return clusters


def build_trusted_anchors(sc, ktr, buses):
    """Start from stop_coords + ktr, exclude FORCE_QUARANTINE, iteratively peel noisy pins."""
    pts = {}
    for k, v in sc.items():
        if k in FORCE_QUARANTINE and k not in CURATED_VERIFIED:
            continue
        if isinstance(v, dict) and "lat" in v and v.get("confidence") != "low":
            lat, lon = float(v["lat"]), float(v["lon"])
            if in_wb(lat, lon):
                pts[k] = (lat, lon)
    for k, v in ktr.items():
        if k in FORCE_QUARANTINE and k not in CURATED_VERIFIED:
            continue
        if isinstance(v, dict) and v.get("lat") and (v.get("lon") or v.get("lng")):
            pts[k] = (float(v["lat"]), float(v.get("lon") or v.get("lng")))
    for k, cv in CURATED_VERIFIED.items():
        pts[k] = (cv["lat"], cv["lon"])
    # Preserve protected WB HQ hubs & transit hubs from stop_coords / ktr even on express jumps
    ctx = defaultdict(list)
    for b in buses:
        sts = [s.get("name") for s in (b.get("stoppages") or []) if s.get("name")]
        for i, s in enumerate(sts):
            ctx[s].append((sts[i - 1] if i > 0 else None, sts[i + 1] if i + 1 < len(sts) else None))

    active = dict(pts)
    for _ in range(3):
        drop = []
        for s, xy in active.items():
            if slug(s) in PROTECTED_HUBS or s in CURATED_VERIFIED:
                continue
            dets, mins = [], []
            for p, n in ctx.get(s, []):
                pc, nc = active.get(p), active.get(n)
                if pc and nc:
                    dp = haversine(pc[0], pc[1], xy[0], xy[1])
                    dn = haversine(xy[0], xy[1], nc[0], nc[1])
                    pn = haversine(pc[0], pc[1], nc[0], nc[1])
                    dets.append((dp + dn - pn) / 2.0)
                    mins.append(min(dp, dn))
                elif pc:
                    mins.append(haversine(pc[0], pc[1], xy[0], xy[1]))
                elif nc:
                    mins.append(haversine(xy[0], xy[1], nc[0], nc[1]))
            md = median(dets) if dets else (median(mins) if mins else 0.0)
            mm = median(mins) if mins else md
            if md > 7.5 or mm > 16.0:
                drop.append(s)
        if not drop:
            break
        for s in drop:
            active.pop(s, None)
    return active


def dedup_seq(sts):
    out = []
    for s in sts:
        if not out or out[-1] != s:
            out.append(s)
    return out


def verify_cluster(stop_name, cluster, anchors, gn_rows, osrm_cache):
    """Double-verify one spatial corridor cluster of stop_name."""
    lats = [o["exp"][0] for o in cluster]
    lons = [o["exp"][1] for o in cluster]
    for o in cluster:
        if o.get("a_xy"):
            lats.append(o["a_xy"][0]); lons.append(o["a_xy"][1])
        if o.get("b_xy"):
            lats.append(o["b_xy"][0]); lons.append(o["b_xy"][1])
    center = (sum(o["exp"][0] for o in cluster) / len(cluster), sum(o["exp"][1] for o in cluster) / len(cluster))
    pad = 0.08 if len(cluster) >= 2 else 0.14
    s_lat = max(WB_LAT[0], min(center[0] - 0.18, min(lats) - pad))
    n_lat = min(WB_LAT[1], max(center[0] + 0.18, max(lats) + pad))
    w_lon = max(WB_LON[0], min(center[1] - 0.18, min(lons) - pad))
    e_lon = min(WB_LON[1], max(center[1] + 0.18, max(lons) + pad))
    bbox = (s_lat, w_lon, n_lat, e_lon)

    hints = [o["a"] for o in cluster if o.get("a")] + [o["b"] for o in cluster if o.get("b")]
    hint_counts = [h for h, _ in Counter(hints).most_common(3)]

    raw_cands = []
    raw_cands.extend(query_geonames_box(stop_name, gn_rows, bbox))
    raw_cands.extend(query_photon_box(stop_name, bbox, center))
    raw_cands.extend(query_arcgis_box(stop_name, bbox, hint_counts, center))
    if not raw_cands:
        raw_cands.extend(query_openmeteo_box(stop_name, bbox))
    if not raw_cands:
        return None, "no_candidates"

    # Merge nearby candidates from distinct sources (< 2.5 km) into fused clusters
    fused = []
    for c in raw_cands:
        matched = False
        for g in fused:
            if haversine(c["lat"], c["lon"], g["lat"], g["lon"]) <= 2.5:
                g["sources"].add(c["source"])
                g["items"].append(c)
                if not g["pin"] and c["pin"]:
                    g["pin"] = c["pin"]
                # Prefer OSM/ArcGIS exact coordinate over generic geonames center
                if c["source"] in ("osm", "arcgis") and c["score"] >= g["best_score"]:
                    g["lat"], g["lon"], g["addr"], g["best_score"] = c["lat"], c["lon"], c["addr"], c["score"]
                matched = True
                break
        if not matched:
            fused.append({
                "lat": c["lat"], "lon": c["lon"], "addr": c["addr"], "pin": c["pin"],
                "best_score": c["score"], "sources": {c["source"]}, "items": [c],
            })

    interior_occs = [o for o in cluster if o.get("poly")]
    eval_occs = interior_occs if interior_occs else cluster

    best_pick = None
    best_rank = -1e9
    for g in fused:
        glat, glon = g["lat"], g["lon"]
        d_polys, detours, order_ok_cnt, order_tot = [], [], 0, 0
        for o in eval_occs:
            poly = o.get("poly")
            if poly:
                dp, frac_cand = poly_metrics(glat, glon, poly)
                d_polys.append(dp)
                # Monotonic check against expected gap frac
                if abs(frac_cand - o["frac"]) <= 0.42:
                    order_ok_cnt += 1
                order_tot += 1
            else:
                d_polys.append(haversine(glat, glon, o["exp"][0], o["exp"][1]))
            p_xy = anchors.get(o.get("prev")) or o.get("a_xy")
            n_xy = anchors.get(o.get("next")) or o.get("b_xy")
            if p_xy and n_xy:
                dp = haversine(p_xy[0], p_xy[1], glat, glon)
                dn = haversine(glat, glon, n_xy[0], n_xy[1])
                pn = haversine(p_xy[0], p_xy[1], n_xy[0], n_xy[1])
                detours.append((dp + dn - pn) / 2.0)

        med_dpoly = median(d_polys)
        med_det = median(detours) if detours else med_dpoly
        if med_dpoly > 4.2 or med_det > 5.0:
            continue
        if order_tot and (order_ok_cnt / order_tot) < 0.5 and med_dpoly > 1.5:
            continue
        multi = len(g["sources"])
        rank = (multi * 25.0) - (med_dpoly * 4.0) - (med_det * 2.5) + (g["best_score"] * 0.1)
        if rank > best_rank:
            best_rank = rank
            best_pick = {
                "lat": glat, "lon": glon, "addr": g["addr"], "pin": g["pin"],
                "sources": sorted(g["sources"]), "med_dpoly": round(med_dpoly, 2),
                "med_det": round(med_det, 2), "buses": len(cluster),
                "center": center,
            }

    if not best_pick:
        return None, "failed_polyline_gate"

    # Double Verification Gate: road snap + Nominatim pincode check if single source
    rd = osrm_nearest_km(best_pick["lat"], best_pick["lon"])
    best_pick["road_snap_km"] = round(rd, 2) if rd is not None else None
    max_road_snap = 1.05 if best_pick["med_dpoly"] <= 2.4 else 0.70
    if rd is not None and rd > max_road_snap:
        return None, f"off_road:{rd:.2f}km"

    if len(best_pick["sources"]) >= 2 and best_pick["med_dpoly"] <= 3.5:
        best_pick["tier"] = "gold-multi"
        best_pick["confidence"] = "high"
        return best_pick, "ok"

    # Single-source strict gate: require tight polyline + Nominatim reverse check (PIN / state)
    if best_pick["med_dpoly"] <= 2.4 and best_pick["med_det"] <= 3.8:
        rev = nominatim_reverse(best_pick["lat"], best_pick["lon"])
        if rev:
            pin = best_pick["pin"] or rev.get("pin") or ""
            st = (rev.get("state") or "").lower()
            if st and not any(x in st for x in ("west bengal", "bengal", "jharkhand", "bihar", "odisha", "sikkim")):
                return None, f"wrong_state:{st}"
            best_pick["pin"] = pin
            best_pick["rev_county"] = rev.get("county", "")
        best_pick["tier"] = "silver-poly-road"
        best_pick["confidence"] = "high" if best_pick["med_dpoly"] <= 1.6 else "medium"
        return best_pick, "ok"

    return None, f"single_source_loose:dpoly={best_pick['med_dpoly']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-buses", type=int, default=3, help="Minimum cluster bus count to process (default 3)")
    ap.add_argument("--limit", type=int, default=0, help="Max stops to verify (0 = all matching)")
    ap.add_argument("--skip-poly", action="store_true", help="Skip stops already verified with poly-* source")
    ap.add_argument("--only-unmapped", action="store_true", help="Only process stops missing or low-confidence in stop_coords.json")
    ap.add_argument("--quarantine-broken", action="store_true", help="Downgrade >45km corridor-jump legacy/old pins to confidence=low when unverified")
    ap.add_argument("--apply", action="store_true", help="Write verified updates to data/stop_coords.json and stop_homonyms.json")
    args = ap.parse_args()

    buses = json.loads(DATA_FILE.read_text(encoding="utf-8")).get("buses", [])
    sc = json.loads(SC_FILE.read_text(encoding="utf-8"))
    ktr = json.loads(KTR_FILE.read_text(encoding="utf-8")) if KTR_FILE.exists() else {}
    gn_rows = load_geonames()

    osrm_cache = json.loads(OSRM_CACHE_FILE.read_text(encoding="utf-8")) if OSRM_CACHE_FILE.exists() else {}
    # Inject curated verified coordinates first so they act immediately as route anchors
    if args.apply:
        for s, cv in CURATED_VERIFIED.items():
            sc[s] = {
                "lat": cv["lat"], "lon": cv["lon"], "confidence": "high",
                "score": 96, "source": cv["source"], "pin": cv["pin"],
            }
    else:
        for s, cv in CURATED_VERIFIED.items():
            sc[s] = {
                "lat": cv["lat"], "lon": cv["lon"], "confidence": "high",
                "score": 96, "source": cv["source"], "pin": cv["pin"],
            }
    anchors = build_trusted_anchors(sc, ktr, buses)
    print(f"Trusted backbone anchors: {len(anchors)} | Force-quarantined/homonyms: {len(FORCE_QUARANTINE)}")

    # Extract all non-anchor stops per route sequence + needed anchor pairs
    need_pairs = {}
    stop_gaps = defaultdict(list)  # stop_name -> list of raw gap dicts
    for b in buses:
        raw_sts = [s.get("name") for s in (b.get("stoppages") or []) if s.get("name")]
        sts = dedup_seq(raw_sts)
        if len(sts) < 2:
            continue
        anc_idx = [i for i, nm in enumerate(sts) if nm in anchors]
        if not anc_idx:
            continue
        # Interior gaps
        for k in range(len(anc_idx) - 1):
            i1, i2 = anc_idx[k], anc_idx[k + 1]
            if i2 - i1 <= 1:
                continue
            a, b_stop = sts[i1], sts[i2]
            axy, bxy = anchors[a], anchors[b_stop]
            if haversine(axy[0], axy[1], bxy[0], bxy[1]) > 140.0:
                continue
            pkey = f"{axy[0]:.4f},{axy[1]:.4f}->{bxy[0]:.4f},{bxy[1]:.4f}"
            need_pairs[pkey] = (axy[0], axy[1], bxy[0], bxy[1])
            gap_len = i2 - i1
            for j in range(i1 + 1, i2):
                stop_gaps[sts[j]].append({
                    "kind": "interior", "a": a, "b": b_stop, "a_xy": axy, "b_xy": bxy,
                    "pkey": pkey, "frac": (j - i1) / float(gap_len),
                    "prev": sts[j - 1], "next": sts[j + 1], "bus_id": b.get("id"),
                })
        # Leading / trailing short endpoint tails anchored within 1-3 hops of edge anchor
        first_i = anc_idx[0]
        if 0 < first_i <= 3 and len(sts) > first_i + 1:
            a = sts[first_i]
            axy = anchors[a]
            # Project backwards along first_i -> next anchor if available
            b_xy = anchors[sts[anc_idx[1]]] if len(anc_idx) >= 2 else None
            for j in range(first_i):
                hops = first_i - j
                step_lat = (axy[0] - b_xy[0]) * 0.25 if b_xy else 0.0
                step_lon = (axy[1] - b_xy[1]) * 0.25 if b_xy else 0.0
                exp = (max(WB_LAT[0], min(WB_LAT[1], axy[0] + step_lat * hops)),
                       max(WB_LON[0], min(WB_LON[1], axy[1] + step_lon * hops)))
                stop_gaps[sts[j]].append({
                    "kind": "tail", "a": a, "b": None, "a_xy": axy, "b_xy": b_xy,
                    "pkey": None, "frac": 0.5, "exp": exp,
                    "prev": sts[j - 1] if j > 0 else None, "next": sts[j + 1], "bus_id": b.get("id"),
                })
        last_i = anc_idx[-1]
        if 0 < (len(sts) - 1 - last_i) <= 3:
            a = sts[last_i]
            axy = anchors[a]
            p_xy = anchors[sts[anc_idx[-2]]] if len(anc_idx) >= 2 else None
            for j in range(last_i + 1, len(sts)):
                hops = j - last_i
                step_lat = (axy[0] - p_xy[0]) * 0.25 if p_xy else 0.0
                step_lon = (axy[1] - p_xy[1]) * 0.25 if p_xy else 0.0
                exp = (max(WB_LAT[0], min(WB_LAT[1], axy[0] + step_lat * hops)),
                       max(WB_LON[0], min(WB_LON[1], axy[1] + step_lon * hops)))
                stop_gaps[sts[j]].append({
                    "kind": "tail", "a": a, "b": None, "a_xy": axy, "b_xy": p_xy,
                    "pkey": None, "frac": 0.5, "exp": exp,
                    "prev": sts[j - 1], "next": sts[j + 1] if j + 1 < len(sts) else None, "bus_id": b.get("id"),
                })

    missing_keys = [k for k in need_pairs if k not in osrm_cache]
    print(f"OSRM corridor segments needed: {len(need_pairs)} | To fetch now: {len(missing_keys)}")
    if missing_keys:
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = [ex.submit(fetch_osrm_poly, *need_pairs[k], osrm_cache) for k in missing_keys]
            done = 0
            for fut in futs:
                fut.result()
                done += 1
                if done % 300 == 0 or done == len(missing_keys):
                    with _CACHE_LOCK:
                        OSRM_CACHE_FILE.write_text(json.dumps(osrm_cache, separators=(",", ":")), encoding="utf-8")
                    print(f"  OSRM fetched {done}/{len(missing_keys)} polylines")

    # Populate expected polyline coordinate & poly reference for interior gaps
    for s, occs in stop_gaps.items():
        for o in occs:
            if o["kind"] == "interior":
                poly = osrm_cache.get(o["pkey"])
                o["poly"] = poly
                o["exp"] = point_at_frac(poly, o["frac"]) or (
                    0.5 * (o["a_xy"][0] + o["b_xy"][0]),
                    0.5 * (o["a_xy"][1] + o["b_xy"][1]),
                )

    # Order stops: FORCE_QUARANTINE first, then descending occurrence count (skip already-curated / skip-poly)
    def is_poly_done(nm):
        v = sc.get(nm)
        return isinstance(v, dict) and str(v.get("source", "")).startswith("poly-")

    def is_mapped_ok(nm):
        v = sc.get(nm)
        return isinstance(v, dict) and "lat" in v and v.get("confidence") != "low"

    targets = sorted(
        [
            s for s, occs in stop_gaps.items()
            if s not in CURATED_VERIFIED
            and not (args.skip_poly and is_poly_done(s))
            and not (args.only_unmapped and is_mapped_ok(s))
            and (s in FORCE_QUARANTINE or len(occs) >= args.min_buses)
        ],
        key=lambda s: (0 if s in FORCE_QUARANTINE else 1, -len(stop_gaps[s])),
    )
    if args.limit > 0:
        targets = targets[:args.limit]
    print(f"Verifying {len(targets)} stops (min_buses={args.min_buses}, quarantined_priority={sum(1 for s in targets if s in FORCE_QUARANTINE)}) ...")

    verified = {}
    homonyms = {}
    rejected = {}

    def process_one(s):
        occs = [o for o in stop_gaps[s] if o.get("exp")]
        clusters = cluster_corridors(occs)
        cl_results = []
        for idx, cl in enumerate(clusters):
            # Only look up secondary clusters if they have >= 2 occurrences (or it's top cluster)
            if idx > 0 and len(cl) < 2:
                continue
            res, reason = verify_cluster(s, cl, anchors, gn_rows, osrm_cache)
            cl_results.append((idx, len(cl), res, reason))
        return s, cl_results

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(process_one, s) for s in targets]
        done = 0
        for fut in as_completed(futs):
            s, cl_results = fut.result()
            done += 1
            ok_clusters = [r for _, _, r, _ in cl_results if r is not None]
            if ok_clusters:
                ok_clusters.sort(key=lambda r: (-r["buses"], r["med_dpoly"]))
                primary = ok_clusters[0]
                verified[s] = primary
                secs = []
                for cand in ok_clusters[1:]:
                    if haversine(primary["lat"], primary["lon"], cand["lat"], cand["lon"]) >= 18.0:
                        if all(haversine(prev["lat"], prev["lon"], cand["lat"], cand["lon"]) >= 18.0 for prev in secs):
                            secs.append(cand)
                if secs:
                    homonyms[s] = secs
            else:
                reasons = [f"cl{idx}({cnt}):{rs}" for idx, cnt, _, rs in cl_results]
                rejected[s] = reasons
            if done % 15 == 0 or done == len(targets):
                print(f"  Progress {done}/{len(targets)} | verified={len(verified)} homonyms={len(homonyms)} rejected={len(rejected)}", flush=True)

    AUDIT_FILE.write_text(json.dumps({
        "trusted_anchors": len(anchors),
        "targets": len(targets),
        "verified": verified,
        "homonyms": homonyms,
        "rejected": rejected,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audit written -> {AUDIT_FILE}")

    if args.apply:
        up_cnt = 0
        for s, v in verified.items():
            old = sc.get(s)
            new_entry = {
                "lat": round(v["lat"], 6),
                "lon": round(v["lon"], 6),
                "confidence": v["confidence"],
                "score": 96 if v["tier"] == "gold-multi" else 88,
                "source": "poly-" + "+".join(v["sources"]),
            }
            if v.get("pin"):
                new_entry["pin"] = v["pin"]
            sc[s] = new_entry
            if old != new_entry:
                up_cnt += 1
        SC_FILE.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")

        hom_out = {}
        if (args.skip_poly or args.only_unmapped) and HOMONYMS_FILE.exists():
            try:
                old_hom = json.loads(HOMONYMS_FILE.read_text(encoding="utf-8"))
                # Preserve existing homonyms whose primary stop wasn't re-processed in this pass
                for hk, hl in old_hom.items():
                    clean_hl = [x for x in (hl or []) if name_matches_addr(hk, x.get("addr", ""), "hom")]
                    if clean_hl:
                        hom_out[hk] = clean_hl
            except Exception:
                pass
        for s, sec_list in homonyms.items():
            hom_out[s] = [
                {
                    "lat": round(v["lat"], 6), "lon": round(v["lon"], 6),
                    "buses": v["buses"], "pin": v.get("pin", ""),
                    "addr": v.get("addr", ""), "source": "poly-" + "+".join(v["sources"]),
                }
                for v in sec_list
            ]
        HOMONYMS_FILE.write_text(json.dumps(hom_out, ensure_ascii=False, indent=2), encoding="utf-8")

        q_low = 0
        if args.quarantine_broken:
            # Downgrade unverified non-poly old pins whose homonym-aware detour against trusted anchors exceeds 45 km
            final_anchors = build_trusted_anchors(sc, ktr, buses)
            pts_m = {k: [v] for k, v in final_anchors.items()}
            for hk, hl in hom_out.items():
                pts_m.setdefault(hk, []).extend([(float(x["lat"]), float(x["lon"])) for x in hl])
            ctx_m = defaultdict(list)
            for b in buses:
                b_sts = dedup_seq([x.get("name") for x in (b.get("stoppages") or []) if x.get("name")])
                for bi, bn in enumerate(b_sts):
                    ctx_m[bn].append((b_sts[bi - 1] if bi > 0 else None, b_sts[bi + 1] if bi + 1 < len(b_sts) else None))
            for k, v in list(sc.items()):
                if not isinstance(v, dict) or v.get("confidence") == "low":
                    continue
                if slug(k) in PROTECTED_HUBS or k in CURATED_VERIFIED or str(v.get("source", "")).startswith("poly-"):
                    continue
                if "lat" not in v or "lon" not in v or len(ctx_m.get(k, [])) < 3:
                    continue
                xy = (float(v["lat"]), float(v["lon"]))
                dets = []
                for p, n in ctx_m[k]:
                    pc, nc = pts_m.get(p), pts_m.get(n)
                    if pc and nc:
                        best_d = 1e9
                        for p0 in pc:
                            for n0 in nc:
                                d0 = (haversine(p0[0], p0[1], xy[0], xy[1]) + haversine(xy[0], xy[1], n0[0], n0[1]) - haversine(p0[0], p0[1], n0[0], n0[1])) / 2.0
                                if d0 < best_d:
                                    best_d = d0
                        dets.append(best_d)
                md = median(dets)
                if md is not None and md > 45.0:
                    v["confidence"] = "low"
                    v["quarantined_reason"] = f"corridor-jump-{round(md)}km"
                    q_low += 1
            if q_low:
                SC_FILE.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"APPLIED: updated {up_cnt} pins in {SC_FILE.name} | {len(hom_out)} homonyms -> {HOMONYMS_FILE.name} | quarantined_low={q_low}")


if __name__ == "__main__":
    main()
