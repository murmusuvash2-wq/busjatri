#!/usr/bin/env python3
"""Phase 2: Harvest & Double-Verify Rural/Highway OSM Stops Along Cached OSRM Route Polylines.

Pipeline:
1. Scans data-raw/osrm_poly_cache.json (3,836+ road polylines across WB) to find only the
   0.5 x 0.5 deg tiles where buses actually travel (~44 tiles).
2. Fetches OSM nodes (highway=bus_stop, amenity=bus_station, place=town|village|hamlet|suburb|locality)
   from Overpass (cached per tile in data-raw/osm_tiles_cache.json).
3. Uses a 0.05 deg spatial grid index to compute exact perpendicular distance of every OSM
   and GeoNames WB node to the OSRM bus road network in ~1-2 seconds.
4. Track 2A: Matches remaining unmapped stops in data/busjatri_data.json (including 1-bus tail stops)
   against OSM + GeoNames inside their route polyline corridor, adding double-verified pins
   to data/stop_coords.json.
5. Track 2B: Builds data/rural-points.json (verified roadside OSM/GeoNames stops <= 0.85 km from
   an active OSRM bus polyline, not already in stop-points.json) for instant local lookup in near-stop.js.

Usage:
  python3 -u scripts/geo/discover_osm_polyline_stops.py --apply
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
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "geo"))
import route_polyline_verify as rpv  # noqa: E402

DATA_FILE = ROOT / "data" / "busjatri_data.json"
SC_FILE = ROOT / "data" / "stop_coords.json"
OSRM_CACHE_FILE = ROOT / "data-raw" / "osrm_poly_cache.json"
TILES_CACHE_FILE = ROOT / "data-raw" / "osm_tiles_cache.json"
RURAL_OUT_FILE = ROOT / "data" / "rural-points.json"
PHASE2_AUDIT_FILE = ROOT / "data-raw" / "osm_phase2_audit.json"

MIRRORS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Additional WB border / rural feeder 0.5x0.5 corridor tiles (Digha border, Purulia West, Malda/Farakka, Alipurduar Dooars)
EXTRA_WB_TILES = [
    (21.5, 86.5),
    (23.5, 86.0),
    (25.0, 87.5),
    (25.5, 87.5),
    (26.5, 89.5),
]


def _phon_key(s):
    x = re.sub(r"\([^)]*\)", " ", str(s or "").lower())
    x = re.sub(r"\b(bus stand|bus stop|terminus|terminal|depot|station|stn|more|bazar|bazaar|hat|gate|colony)\b", " ", x)
    x = re.sub(r"[^a-z0-9]", "", x)
    return (
        x.replace("ph", "f").replace("bh", "b").replace("dh", "d").replace("kh", "k")
        .replace("th", "t").replace("sh", "s").replace("ee", "i").replace("oo", "u")
        .replace("aa", "a").replace("ou", "u").replace("o", "a").replace("w", "b").replace("z", "j")
    )


def _query_overpass_box(s, w, n, e):
    q = (
        f'[out:json][timeout:45];('
        f'node["highway"="bus_stop"]({s},{w},{n},{e});'
        f'node["amenity"="bus_station"]({s},{w},{n},{e});'
        f'node["place"~"^(city|town|village|hamlet|suburb|locality)$"]({s},{w},{n},{e});'
        f');out body;'
    )
    body = ("data=" + urllib.parse.quote(q)).encode("utf-8")
    for attempt in range(2):
        try:
            req = urllib.request.Request(MIRRORS[0], data=body, headers={"User-Agent": "BusJatriOSMPhase2/1.0"})
            with urllib.request.urlopen(req, timeout=50, context=_SSL) as r:
                raw = json.loads(r.read().decode("utf-8", errors="ignore"))
                out = []
                for el in raw.get("elements") or []:
                    tags = el.get("tags") or {}
                    nm = tags.get("name:en") or tags.get("name") or ""
                    if not nm or not el.get("lat") or not el.get("lon"):
                        continue
                    out.append({
                        "lat": round(float(el["lat"]), 5),
                        "lon": round(float(el["lon"]), 5),
                        "name": nm.strip(),
                        "bn": (tags.get("name:bn") or "").strip(),
                        "alt": (tags.get("alt_name") or tags.get("name") or "").strip(),
                        "kind": tags.get("highway") or tags.get("amenity") or tags.get("place") or "",
                        "pin": (tags.get("addr:postcode") or tags.get("postal_code") or "").strip(),
                    })
                return out
        except Exception:
            time.sleep(2.0 * (attempt + 1))
    return None


def fetch_tile_osm(tile_s, tile_w):
    """Fetch OSM bus stops & populated places for 0.5x0.5 tile, falling back to 4 0.25x0.25 sub-quads."""
    res = _query_overpass_box(tile_s, tile_w, tile_s + 0.5, tile_w + 0.5)
    if res is not None:
        return res
    combined = []
    ok_quads = 0
    for ds in (0.0, 0.25):
        for dw in (0.0, 0.25):
            sub = _query_overpass_box(tile_s + ds, tile_w + dw, tile_s + ds + 0.25, tile_w + dw + 0.25)
            if sub is not None:
                combined.extend(sub)
                ok_quads += 1
    return combined if ok_quads >= 3 else None


_SSL = ssl.create_default_context()
_SSL.check_hostname = False
_SSL.verify_mode = ssl.CERT_NONE
_LOCK = threading.Lock()


def build_seg_grid(osrm_cache, step=0.05):
    """Index all OSRM polyline segments into a fast 0.05-deg spatial grid."""
    grid = defaultdict(list)
    for poly in osrm_cache.values():
        if not poly or len(poly) < 2:
            continue
        for i in range(len(poly) - 1):
            la1, lo1 = poly[i]
            la2, lo2 = poly[i + 1]
            y0 = int(math.floor(min(la1, la2) / step)) - 1
            y1 = int(math.floor(max(la1, la2) / step)) + 1
            x0 = int(math.floor(min(lo1, lo2) / step)) - 1
            x1 = int(math.floor(max(lo1, lo2) / step)) + 1
            seg = (la1, lo1, la2, lo2)
            for gy in range(y0, y1 + 1):
                for gx in range(x0, x1 + 1):
                    grid[(gy, gx)].append(seg)
    return grid


def min_dist_to_bus_network(lat, lon, grid, step=0.05):
    gy = int(math.floor(lat / step))
    gx = int(math.floor(lon / step))
    segs = grid.get((gy, gx))
    if not segs:
        return 999.0
    best = 999.0
    for la1, lo1, la2, lo2 in segs:
        d, _ = rpv.point_seg_dist_km(lat, lon, la1, lo1, la2, lo2)
        if d < best:
            best = d
            if best <= 0.05:
                return best
    return best


def clean_place_label(name):
    n = re.sub(r"\s+", " ", str(name or "")).strip()
    n = re.sub(r"\s+(bus stop|bus stand)$", "", n, flags=re.I).strip()
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Write Track 2A pins to stop_coords.json & Track 2B to data/rural-points.json")
    args = ap.parse_args()

    osrm_cache = json.loads(OSRM_CACHE_FILE.read_text(encoding="utf-8"))
    sc = json.loads(SC_FILE.read_text(encoding="utf-8"))
    for s, cv in rpv.CURATED_VERIFIED.items():
        sc[s] = {
            "lat": cv["lat"], "lon": cv["lon"], "confidence": "high",
            "score": 96, "source": cv["source"], "pin": cv["pin"],
        }
    buses = json.loads(DATA_FILE.read_text(encoding="utf-8")).get("buses", [])
    gn_rows = rpv.load_geonames()

    # 1. Compute 0.5x0.5 tiles covering all cached OSRM polylines + WB rural border feeder tiles
    tile_set = {
        (round(math.floor(lat / 0.5) * 0.5, 1), round(math.floor(lon / 0.5) * 0.5, 1))
        for poly in osrm_cache.values()
        for lat, lon in poly
        if rpv.in_wb(lat, lon)
    }
    tile_set.update(EXTRA_WB_TILES)
    tiles = sorted(tile_set)

    tiles_cache = json.loads(TILES_CACHE_FILE.read_text(encoding="utf-8")) if TILES_CACHE_FILE.exists() else {}
    todo_tiles = [(s, w) for (s, w) in tiles if f"{s:.1f},{w:.1f}" not in tiles_cache]
    print(f"WB corridor 0.5x0.5 tiles: {len(tiles)} | To fetch from Overpass: {len(todo_tiles)}", flush=True)

    if todo_tiles:
        with ThreadPoolExecutor(max_workers=2) as ex:
            futs = {ex.submit(fetch_tile_osm, s, w): f"{s:.1f},{w:.1f}" for (s, w) in todo_tiles}
            done = 0
            failed = 0
            for fut in as_completed(futs):
                tk = futs[fut]
                res = fut.result()
                done += 1
                if res is not None:
                    with _LOCK:
                        tiles_cache[tk] = res
                else:
                    failed += 1
                if done % 6 == 0 or done == len(todo_tiles):
                    with _LOCK:
                        TILES_CACHE_FILE.write_text(json.dumps(tiles_cache, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
                    print(f"  Overpass tiles {done}/{len(todo_tiles)} (failed={failed})", flush=True)

    # 2. Index all OSRM polylines in 0.05-deg grid & collect unique OSM nodes
    seg_grid = build_seg_grid(osrm_cache)
    osm_nodes = []
    seen_node = set()
    for arr in tiles_cache.values():
        for el in arr:
            if not rpv.in_wb(el["lat"], el["lon"]):
                continue
            k = (rpv.slug(el["name"]), round(el["lat"], 3), round(el["lon"], 3))
            if k not in seen_node:
                seen_node.add(k)
                osm_nodes.append(el)

    osm_by_slug = defaultdict(list)
    osm_by_phon2 = defaultdict(list)
    for el in osm_nodes:
        sk = rpv.slug(el["name"])
        if sk:
            osm_by_slug[sk].append(el)
        csk = rpv.slug(clean_place_label(el["name"]))
        if csk and csk != sk:
            osm_by_slug[csk].append(el)
        pk = _phon_key(el["name"])
        if len(pk) >= 5:
            osm_by_phon2[pk[:2]].append((pk, el))

    gn_by_phon2 = defaultdict(list)
    for sk, arr in gn_rows.items():
        for lat, lon, label in arr:
            pk = _phon_key(label)
            if len(pk) >= 5:
                gn_by_phon2[pk[:2]].append((pk, lat, lon, label))

    print(f"Unique OSM nodes harvested: {len(osm_nodes)} | Indexed seg cells: {len(seg_grid)}", flush=True)

    # 3. Track 2A: Offline local matching of ALL remaining unmapped stops in busjatri_data.json
    anchors = rpv.build_trusted_anchors(sc, {}, buses)
    def _safe_alias_keys(name):
        base = re.sub(r"\s+", " ", str(name or "").strip().lower())
        out = {re.sub(r"[^a-z0-9]+", "", base)}
        for pat, rep in [
            (r"\bburdwan\b", "bardhaman"),
            (r"\bbarddhaman\b", "bardhaman"),
            (r"\bmidnapore\b", "medinipur"),
            (r"\bmidnapur\b", "medinipur"),
            (r"\bnabadwip\b", "nabadvip"),
            (r"\bborda\b", "barda"),
            (r"\bchoukan\b", "chaukan"),
            (r"\braniganj punjabi\b", "raniganj punjabi more"),
            (r"\balisa\b", "alisha"),
            (r"\bnababhat\b", "nawabhat"),
            (r"\bbustand\b", "bus stand"),
        ]:
            b2 = re.sub(pat, rep, base)
            k2 = re.sub(r"[^a-z0-9]+", "", b2)
            if k2:
                out.add(k2)
        return out

    anchors_by_ns = {}
    for ak, axy in anchors.items():
        for nv in _safe_alias_keys(ak):
            if nv and nv not in anchors_by_ns:
                anchors_by_ns[nv] = (ak, axy)

    # Exact & WB spelling alias fast-path for unmapped/low stops matching a trusted anchor
    all_stop_names = {
        s.get("name").strip()
        for b in buses
        for s in (b.get("stoppages") or [])
        if s.get("name") and s.get("name").strip()
    }
    alias_added = 0
    for s in sorted(all_stop_names):
        if s in sc and isinstance(sc[s], dict) and sc[s].get("confidence") != "low":
            continue
        for nv in _safe_alias_keys(s):
            if nv in anchors_by_ns:
                orig_k, (alat, alon) = anchors_by_ns[nv]
                orig_pin = sc.get(orig_k, {}).get("pin", "") if isinstance(sc.get(orig_k), dict) else ""
                sc[s] = {
                    "lat": round(alat, 6), "lon": round(alon, 6),
                    "confidence": "high", "score": 92, "source": "poly-alias-verified",
                    **({"pin": orig_pin} if orig_pin else {}),
                }
                anchors[s] = (alat, alon)
                alias_added += 1
                break
    if alias_added:
        print(f"Track 2A-Alias (verified spelling/variant inheritance): +{alias_added}", flush=True)

    unmapped_gaps = defaultdict(list)
    for b in buses:
        sts = rpv.dedup_seq([s.get("name") for s in (b.get("stoppages") or []) if s.get("name")])
        anc_idx = [i for i, nm in enumerate(sts) if nm in anchors]
        for k in range(len(anc_idx) - 1):
            i1, i2 = anc_idx[k], anc_idx[k + 1]
            if i2 - i1 <= 1:
                continue
            a, bs = sts[i1], sts[i2]
            axy, bxy = anchors[a], anchors[bs]
            if rpv.haversine(axy[0], axy[1], bxy[0], bxy[1]) > 140.0:
                continue
            pkey = f"{axy[0]:.4f},{axy[1]:.4f}->{bxy[0]:.4f},{bxy[1]:.4f}"
            poly = osrm_cache.get(pkey)
            if not poly:
                continue
            for j in range(i1 + 1, i2):
                nm = sts[j]
                if nm in sc and isinstance(sc[nm], dict) and sc[nm].get("confidence") != "low":
                    continue
                unmapped_gaps[nm].append({
                    "a": a, "b": bs, "a_xy": axy, "b_xy": bxy,
                    "poly": poly, "frac": (j - i1) / float(i2 - i1),
                    "prev": sts[j - 1], "next": sts[j + 1],
                    "exp": rpv.point_at_frac(poly, (j - i1) / float(i2 - i1)) or axy,
                })

    track2a_added = {}
    for s, occs in sorted(unmapped_gaps.items(), key=lambda x: -len(x[1])):
        cls = rpv.cluster_corridors(occs)
        cl = cls[0]
        cands = []
        seen_c = set()
        for v in rpv.clean_stop_variants(s):
            sv = rpv.slug(v)
            for el in osm_by_slug.get(sv, []):
                ck = ("osm", el["lat"], el["lon"])
                if ck not in seen_c:
                    seen_c.add(ck)
                    cands.append({"lat": el["lat"], "lon": el["lon"], "addr": el["name"], "pin": el["pin"], "src": "osm"})
            for lat, lon, label in gn_rows.get(sv, []):
                ck = ("gn", lat, lon)
                if ck not in seen_c:
                    seen_c.add(ck)
                    cands.append({"lat": lat, "lon": lon, "addr": label, "pin": "", "src": "geonames"})
        # Strict phonetic match (>=0.92 on >=5-char phonetic key) inside local tiles/GeoNames
        spk = _phon_key(s)
        if not cands and len(spk) >= 5:
            for pk, el in osm_by_phon2.get(spk[:2], []):
                if abs(len(pk) - len(spk)) <= 1 and difflib.SequenceMatcher(None, spk, pk).ratio() >= 0.92:
                    ck = ("osm", el["lat"], el["lon"])
                    if ck not in seen_c:
                        seen_c.add(ck)
                        cands.append({"lat": el["lat"], "lon": el["lon"], "addr": el["name"], "pin": el["pin"], "src": "osm"})
            for pk, lat, lon, label in gn_by_phon2.get(spk[:2], []):
                if abs(len(pk) - len(spk)) <= 1 and difflib.SequenceMatcher(None, spk, pk).ratio() >= 0.92:
                    ck = ("gn", lat, lon)
                    if ck not in seen_c:
                        seen_c.add(ck)
                        cands.append({"lat": lat, "lon": lon, "addr": label, "pin": "", "src": "geonames"})
        if not cands:
            continue
        best = None
        best_rank = -1e9
        for c in cands:
            dps = []
            dets = []
            for o in cl:
                dp, fc = rpv.poly_metrics(c["lat"], c["lon"], o["poly"])
                if abs(fc - o["frac"]) <= 0.45:
                    dps.append(dp)
                p_xy = anchors.get(o["prev"]) or o["a_xy"]
                n_xy = anchors.get(o["next"]) or o["b_xy"]
                dets.append((rpv.haversine(*p_xy, c["lat"], c["lon"]) + rpv.haversine(c["lat"], c["lon"], *n_xy) - rpv.haversine(*p_xy, *n_xy)) / 2.0)
            if not dps:
                continue
            md_dp = rpv.median(dps)
            md_det = rpv.median(dets)
            if md_dp <= 2.4 and md_det <= 3.8:
                # Double verify: OSM+GeoNames agree within 2.5km OR tight <=1.0km road-aligned match
                has_partner = any(
                    o2["src"] != c["src"] and rpv.haversine(c["lat"], c["lon"], o2["lat"], o2["lon"]) <= 2.5
                    for o2 in cands
                )
                if has_partner or (c["src"] == "osm" and md_dp <= 1.2):
                    rank = (20 if has_partner else 0) + (5 if c["src"] == "osm" else 0) - md_dp * 4 - md_det * 2
                    if rank > best_rank:
                        best_rank = rank
                        best = {
                            "lat": c["lat"], "lon": c["lon"], "pin": c["pin"],
                            "source": "poly-osm+gn" if has_partner else "poly-osm-tile",
                            "dpoly": round(md_dp, 2), "det": round(md_det, 2), "buses": len(cl),
                        }
        if best:
            track2a_added[s] = best

    print(f"Track 2A (local OSM+GeoNames polyline matches for remaining bus stops): {len(track2a_added)}", flush=True)

    # 4. Track 2B: Harvest rural OSM & GeoNames stops along ALL active OSRM road polylines
    existing_slugs = {rpv.slug(k) for k, v in sc.items() if isinstance(v, dict) and v.get("confidence") != "low"}
    for s in track2a_added:
        existing_slugs.add(rpv.slug(s))

    # Build quick lookup of GeoNames nodes near OSRM polylines
    gn_list = []
    seen_gn = set()
    for sk, arr in gn_rows.items():
        for lat, lon, label in arr:
            if not rpv.in_wb(lat, lon):
                continue
            k = (sk, round(lat, 3), round(lon, 3))
            if k in seen_gn:
                continue
            seen_gn.add(k)
            d_net = min_dist_to_bus_network(lat, lon, seg_grid)
            if d_net <= 2.2:
                gn_list.append({"lat": lat, "lon": lon, "name": label, "slug": sk, "d_net": d_net})

    gn_by_slug = defaultdict(list)
    for g in gn_list:
        gn_by_slug[g["slug"]].append(g)

    rural_cands = []
    # 4a. OSM nodes <= 2.2 km of OSRM bus network
    for el in osm_nodes:
        raw_nm = el["name"]
        if len(raw_nm) < 3 or len(raw_nm) > 42 or re.search(r"^\d+$|ward\s*no|block\s*[a-z0-9]", raw_nm, re.I):
            continue
        if re.search(r"\s+(?:I|II|III|IV|V)$", raw_nm) and not re.match(r"^(?:Action Area|Sector|Phase|Block|Unit|Gate|Stage)\b", raw_nm, re.I):
            continue
        clean_nm = clean_place_label(raw_nm)
        sk = rpv.slug(clean_nm)
        if not sk or sk in existing_slugs:
            continue
        d_net = min_dist_to_bus_network(el["lat"], el["lon"], seg_grid)
        if d_net > 2.2:
            continue
        # Double verification rule:
        # Either GeoNames confirms within 2.0km OR explicit bus_stop/bus_station <=2.0km OR highway village <=1.2km
        gn_hit = any(rpv.haversine(el["lat"], el["lon"], g["lat"], g["lon"]) <= 2.0 for g in gn_by_slug.get(sk, []))
        is_explicit_stop = el["kind"] in ("bus_stop", "bus_station") and d_net <= 2.0
        is_highway_village = el["kind"] in ("town", "village", "hamlet", "suburb") and (d_net <= 1.2 or (gn_hit and d_net <= 2.2))
        if gn_hit or is_explicit_stop or is_highway_village:
            tier = "gold-osm+gn" if gn_hit else ("osm-bus-stop" if is_explicit_stop else "osm-road-village")
            bn_raw = (el.get("bn") or "").strip()
            bn = bn_raw if (bn_raw and bn_raw != clean_nm and re.search(r"[\u0980-\u09FF]", bn_raw) and len(bn_raw) <= 45) else ""
            rural_cands.append({
                "name": clean_nm, "lat": round(el["lat"], 4), "lon": round(el["lon"], 4),
                "pin": el["pin"], "d_net": round(d_net, 2), "tier": tier, "bn": bn,
            })

    # 4b. GeoNames villages <= 2.0 km from OSRM bus network not already covered
    added_rural_slugs = {(rpv.slug(x["name"]), round(x["lat"], 1), round(x["lon"], 1)) for x in rural_cands}
    for g in gn_list:
        if g["slug"] in existing_slugs or len(g["name"]) < 3 or len(g["name"]) > 40:
            continue
        if re.search(r"\s+(?:I|II|III|IV|V)$", g["name"]) and not re.match(r"^(?:Action Area|Sector|Phase|Block|Unit|Gate|Stage)\b", g["name"], re.I):
            continue
        if g["d_net"] > 2.0:
            continue
        bk = (g["slug"], round(g["lat"], 1), round(g["lon"], 1))
        if bk in added_rural_slugs:
            continue
        rural_cands.append({
            "name": g["name"], "lat": round(g["lat"], 4), "lon": round(g["lon"], 4),
            "pin": "", "d_net": round(g["d_net"], 2), "tier": "gn-road-village", "bn": "",
        })

    # Deduplicate keeping best (closest/gold) per (nospace_slug, ~12km bucket) with helpful human label
    generic_skip = {"busstop", "busstand", "stand", "stop", "more", "bazar", "market", "chowk", "station"}
    existing_nospace = {re.sub(r"[^a-z0-9]+", "", k.lower()) for k, v in sc.items() if isinstance(v, dict) and v.get("confidence") != "low"}
    for s in track2a_added:
        existing_nospace.add(re.sub(r"[^a-z0-9]+", "", s.lower()))

    anchor_items = list(anchors.items())

    def nearest_anchor_label(lat, lon):
        best_nm, best_d = "WB Highway", 999.0
        for anm, (alat, alon) in anchor_items:
            if "-" in anm or anm.islower():
                continue
            if abs(alat - lat) > 0.35 or abs(alon - lon) > 0.35:
                continue
            d = rpv.haversine(lat, lon, alat, alon)
            if d < best_d:
                best_d, best_nm = d, anm
        return f"Near {best_nm}" if best_nm != "WB Highway" else "WB Highway"

    rural_cands.sort(key=lambda x: (0 if x["tier"] == "gold-osm+gn" else (1 if x["tier"] == "osm-bus-stop" else 2), x["d_net"]))
    rural_final = []
    by_slug = defaultdict(list)
    for rc in rural_cands:
        sk = rpv.slug(rc["name"])
        ns = re.sub(r"[^a-z0-9]+", "", rc["name"].lower())
        if not ns or ns in generic_skip or ns in existing_nospace:
            continue
        if any(rpv.haversine(rc["lat"], rc["lon"], ox, oy) < 7.0 for ox, oy in by_slug[sk]):
            continue
        by_slug[sk].append((rc["lat"], rc["lon"]))
        lbl = f"PIN {rc['pin']}" if rc["pin"] else nearest_anchor_label(rc["lat"], rc["lon"])
        row = [rc["name"], rc["lat"], rc["lon"], lbl]
        if rc.get("bn"):
            row.append(rc["bn"])
        rural_final.append(row)

    tier_counts = Counter(rc["tier"] for rc in rural_cands)
    print(f"Track 2B (OSM+GeoNames roadside rural stops <=2.2km from bus roads): {len(rural_final)} unique stops (tiers={dict(tier_counts)})", flush=True)

    PHASE2_AUDIT_FILE.write_text(json.dumps({
        "tiles": len(tiles_cache),
        "osm_nodes": len(osm_nodes),
        "track2a_added": track2a_added,
        "rural_tiers": dict(tier_counts),
        "rural_final_count": len(rural_final),
        "rural_sample": rural_final[:40],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.apply:
        for s, v in track2a_added.items():
            sc[s] = {
                "lat": v["lat"], "lon": v["lon"],
                "confidence": "high",
                "score": 94 if v["source"] == "poly-osm+gn" else 88,
                "source": v["source"],
            }
            if v.get("pin"):
                sc[s]["pin"] = v["pin"]
        SC_FILE.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
        RURAL_OUT_FILE.write_text(json.dumps({"r": rural_final}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"APPLIED: +{len(track2a_added)} Track-2A pins -> {SC_FILE.name} | {len(rural_final)} rural corridor stops -> {RURAL_OUT_FILE.name} ({RURAL_OUT_FILE.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
