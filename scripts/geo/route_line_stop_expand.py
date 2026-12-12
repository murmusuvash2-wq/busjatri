#!/usr/bin/env python3
"""Route-Line Stoppage Expansion Engine (2-Tier: Govt/AC Major Junctions vs Rural Full Route).

For every bus route in data/busjatri_data.json:
1. Builds an ordered route corridor from Origin -> Stoppages -> Destination using
   verified coordinates (stop_coords.json + stop_homonyms.json) and OSRM road polylines.
2. Evaluates each consecutive mapped anchor segment (A -> B):
   - Cross-Bus Corridor Inheritance: finds sister buses passing A -> ... -> B whose
     intermediate stops all lie <= 0.65 km off the A->B OSRM polyline in monotonic order.
   - Tier 1 (SBSTC, NBSTC, WBTC, CSTC, Shyamoli, Volvo/AC, Express): only inherits
     major junctions/towns (>= 15 buses, city/town/bus_station, or >= 2 Tier-1 sister buses).
   - Tier 2 (Regular / Rural): inherits all verified sister stops on that exact road, plus
     fills any remaining >= 7.5 km empty highway stretch with verified stops lying <= 0.35 km
     on the OSRM polyline (spaced >= 3.2 km apart, sorted strictly by km along the route).

Usage:
  python3 -u scripts/geo/route_line_stop_expand.py            # Dry-run pilot + preview JSON
  python3 -u scripts/geo/route_line_stop_expand.py --apply    # Write to busjatri_data.json
"""
import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "geo"))
import route_polyline_verify as rpv  # noqa: E402

DATA_FILE = ROOT / "data" / "busjatri_data.json"
SC_FILE = ROOT / "data" / "stop_coords.json"
HOMONYMS_FILE = ROOT / "data" / "stop_homonyms.json"
RURAL_FILE = ROOT / "data" / "rural-points.json"
SP_FILE = ROOT / "data" / "stop-points.json"
TILES_CACHE_FILE = ROOT / "data-raw" / "osm_tiles_cache.json"
OSRM_CACHE_FILE = ROOT / "data-raw" / "osrm_poly_cache.json"
PREVIEW_FILE = ROOT / "data-raw" / "route_line_expand_preview.json"

MIN_RURAL_GAP_KM = 7.5
MIN_STOP_SPACING_KM = 3.2
HIGHWAY_SNAP_KM = 0.35
SISTER_POLY_MAX_KM = 0.65
MAX_SEG_KM = 68.0


def clean_ascii_stop(s):
    nf = unicodedata.normalize("NFKD", str(s or ""))
    out = "".join(ch for ch in nf if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", out).strip()


def is_cd_block_name(nm):
    return bool(re.search(r"\s+(?:I|II|III|IV|V)$", nm) and not re.match(r"^(?:Action Area|Sector|Phase|Block|Unit|Gate|Stage)\b", nm, re.I))


def classify_bus(b):
    txt = f"{b.get('bus_name', '')} {b.get('bus_type', '')} {b.get('operator', '')}".upper()
    if "VOLVO" in txt or ("AC" in txt and "NON" not in txt and "NON-AC" not in txt):
        return "tier1_ac_express"
    if any(k in txt for k in ("EXPRESS", "SUPER", "NON STOP", "NON-STOP", "DELUXE")):
        return "tier1_ac_express"
    if any(k in txt for k in ("SBSTC", "NBSTC", "WBTC", "CSTC", "SHYAMOLI")):
        return "tier1_govt"
    return "tier2_rural"


def _norm_key(s):
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


def poly_total_km(poly):
    if not poly or len(poly) < 2:
        return 0.0
    tot = 0.0
    for i in range(len(poly) - 1):
        tot += rpv.haversine(poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1])
    return tot


def poly_cum_kms(poly):
    cum = [0.0]
    for i in range(len(poly) - 1):
        cum.append(cum[-1] + rpv.haversine(poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1]))
    return cum


def snap_to_poly_km(lat, lon, poly, cum):
    """Return (perp_dist_km, along_km) onto polyline with fast 0.03-deg segment pre-filter."""
    best_d = 999.0
    best_km = 0.0
    for i in range(len(poly) - 1):
        la1, lo1 = poly[i]
        la2, lo2 = poly[i + 1]
        if lat < (la1 if la1 < la2 else la2) - 0.03 or lat > (la1 if la1 > la2 else la2) + 0.03:
            continue
        if lon < (lo1 if lo1 < lo2 else lo2) - 0.03 or lon > (lo1 if lo1 > lo2 else lo2) + 0.03:
            continue
        d, t = rpv.point_seg_dist_km(lat, lon, la1, lo1, la2, lo2)
        if d < best_d:
            best_d = d
            seg_len = cum[i + 1] - cum[i]
            best_km = cum[i] + t * seg_len
    return best_d, best_km


def build_coord_lookup(sc, homonyms):
    """Map stop name -> list of trusted (lat, lon) coords (primary + secondary homonyms)."""
    out = defaultdict(list)
    for k, v in sc.items():
        if isinstance(v, dict) and "lat" in v and "lon" in v and v.get("confidence") != "low":
            la, lo = float(v["lat"]), float(v["lon"])
            if rpv.in_wb(la, lo):
                out[k].append((la, lo))
    for k, arr in (homonyms or {}).items():
        for h in arr or []:
            if "lat" in h and "lon" in h:
                la, lo = float(h["lat"]), float(h["lon"])
                if rpv.in_wb(la, lo):
                    out[k].append((la, lo))
    return out


def best_xy_for_context(name, ref_xy, coords_map):
    cands = coords_map.get(name)
    if not cands:
        return None
    if len(cands) == 1 or not ref_xy:
        return cands[0]
    return min(cands, key=lambda xy: rpv.haversine(ref_xy[0], ref_xy[1], xy[0], xy[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Write expanded stoppages back to data/busjatri_data.json")
    ap.add_argument("--fetch-missing-osrm", action="store_true", help="Fetch missing adjacent OSRM segment polylines for sparse & rural segments")
    args = ap.parse_args()

    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buses = data.get("buses", [])
    sc = json.loads(SC_FILE.read_text(encoding="utf-8"))
    homonyms = json.loads(HOMONYMS_FILE.read_text(encoding="utf-8")) if HOMONYMS_FILE.exists() else {}
    osrm_cache = json.loads(OSRM_CACHE_FILE.read_text(encoding="utf-8")) if OSRM_CACHE_FILE.exists() else {}
    tiles_cache = json.loads(TILES_CACHE_FILE.read_text(encoding="utf-8")) if TILES_CACHE_FILE.exists() else {}
    rural_raw = json.loads(RURAL_FILE.read_text(encoding="utf-8")).get("r", []) if RURAL_FILE.exists() else []
    sp_raw = json.loads(SP_FILE.read_text(encoding="utf-8")).get("s", []) if SP_FILE.exists() else []

    coords_map = build_coord_lookup(sc, homonyms)

    # Stop frequencies + Major-junction classification for Tier 1 Govt/AC
    stop_freq = Counter()
    tier1_seg_stops = defaultdict(Counter)  # (A, B) -> Counter(stop_name) across Tier-1 buses
    major_kinds = set()
    for arr in tiles_cache.values():
        for el in arr:
            if el.get("kind") in ("city", "town", "bus_station"):
                major_kinds.add(_norm_key(el.get("name")))

    for b in buses:
        for s in (b.get("stoppages") or []):
            nm = (s.get("name") or "").strip()
            if nm:
                stop_freq[nm] += 1

    def is_major_junction(nm):
        if stop_freq.get(nm, 0) >= 22:
            return True
        if rpv.slug(nm) in rpv.PROTECTED_HUBS:
            return True
        if _norm_key(nm) in major_kinds and stop_freq.get(nm, 0) >= 4:
            return True
        if re.search(r"\b(station|bus stand|depot|tncbt|city center|city centre|airport|bridge|bypass)\b", nm, re.I) and stop_freq.get(nm, 0) >= 6:
            return True
        return False

    # Spatial grid index for highway candidate points (stop-points + rural-points)
    # Grid cell = 0.10 deg (~11 km)
    hw_grid = defaultdict(list)
    seen_hw = set()
    for row in sp_raw:
        nm, la, lo, cnt = clean_ascii_stop(row[0]), float(row[1]), float(row[2]), int(row[3] or 1)
        if not rpv.in_wb(la, lo) or len(nm) < 3 or is_cd_block_name(nm):
            continue
        hk = (_norm_key(nm), round(la, 2), round(lo, 2))
        if hk in seen_hw:
            continue
        seen_hw.add(hk)
        hw_grid[(int(math.floor(la / 0.1)), int(math.floor(lo / 0.1)))].append(
            {"name": nm, "lat": la, "lon": lo, "rank": cnt + 50, "src": "sp"}
        )
    for row in rural_raw:
        nm, la, lo = clean_ascii_stop(row[0]), float(row[1]), float(row[2])
        if not rpv.in_wb(la, lo) or len(nm) < 3 or is_cd_block_name(nm):
            continue
        hk = (_norm_key(nm), round(la, 2), round(lo, 2))
        if hk in seen_hw:
            continue
        seen_hw.add(hk)
        hw_grid[(int(math.floor(la / 0.1)), int(math.floor(lo / 0.1)))].append(
            {"name": nm, "lat": la, "lon": lo, "rank": 5, "src": "rural"}
        )

    if args.fetch_missing_osrm:
        miss_pairs = {}
        for b in buses:
            tier = classify_bus(b)
            sts = [s.get("name", "").strip() for s in (b.get("stoppages") or []) if s.get("name") and s.get("name").strip()]
            if not (tier == "tier2_rural" or len(sts) <= 10):
                continue
            prev = None
            for nm in sts:
                xy = best_xy_for_context(nm, prev, coords_map)
                if xy and prev:
                    d = rpv.haversine(prev[0], prev[1], xy[0], xy[1])
                    if 1.5 <= d <= MAX_SEG_KM:
                        pk = f"{prev[0]:.4f},{prev[1]:.4f}->{xy[0]:.4f},{xy[1]:.4f}"
                        if pk not in osrm_cache and pk not in miss_pairs:
                            miss_pairs[pk] = (prev[0], prev[1], xy[0], xy[1])
                if xy:
                    prev = xy
        print(f"Missing sparse/rural OSRM segments to fetch: {len(miss_pairs)}", flush=True)
        if miss_pairs:
            done = 0
            items = list(miss_pairs.values())
            with ThreadPoolExecutor(max_workers=8) as ex:
                futs = [ex.submit(rpv.fetch_osrm_poly, *coords, osrm_cache) for coords in items]
                for fut in as_completed(futs):
                    fut.result()
                    done += 1
                    if done % 300 == 0 or done == len(items):
                        with rpv._CACHE_LOCK:
                            OSRM_CACHE_FILE.write_text(json.dumps(osrm_cache, separators=(",", ":")), encoding="utf-8")
                        print(f"  OSRM fetched {done}/{len(items)}", flush=True)

    # Index unique sister corridor patterns (A -> B) where both A and B are mapped
    sister_segs = defaultdict(list)
    seen_sister = set()
    for b in buses:
        tier = classify_bus(b)
        sts = [s.get("name").strip() for s in (b.get("stoppages") or []) if s.get("name") and s.get("name").strip()]
        if len(sts) < 3:
            continue
        for i in range(len(sts)):
            if sts[i] not in coords_map:
                continue
            for j in range(i + 2, min(len(sts), i + 25)):
                if sts[j] not in coords_map:
                    continue
                mids = sts[i + 1 : j]
                if not mids:
                    continue
                if tier.startswith("tier1"):
                    for m in mids:
                        tier1_seg_stops[(sts[i], sts[j])][m] += 1
                sk_pat = (sts[i], sts[j], tier, tuple(mids))
                if sk_pat not in seen_sister:
                    seen_sister.add(sk_pat)
                    sister_segs[(sts[i], sts[j])].append((tier, mids))

    print(
        f"Loaded {len(buses)} buses | {len(coords_map)} mapped stops | "
        f"{len(osrm_cache)} OSRM polylines | {len(sister_segs)} sister (A->B) patterns",
        flush=True,
    )

    stats = Counter()
    previews_rural = []
    previews_tier1 = []
    poly_cum_cache = {}

    def get_poly_cum(axy, bxy):
        pkey = f"{axy[0]:.4f},{axy[1]:.4f}->{bxy[0]:.4f},{bxy[1]:.4f}"
        poly = osrm_cache.get(pkey)
        if not poly or len(poly) < 2:
            return None, None
        if pkey not in poly_cum_cache:
            poly_cum_cache[pkey] = poly_cum_kms(poly)
        return poly, poly_cum_cache[pkey]

    # Pre-verify sister candidates per (A, B, poly_key) once for speed
    verified_sister_cache = {}

    def get_verified_sister_stops(a, b_stop, axy, bxy, poly, cum, tier):
        ck = (a, b_stop, round(axy[0], 3), round(bxy[0], 3), tier)
        if ck in verified_sister_cache:
            return verified_sister_cache[ck]
        total_km = cum[-1]
        if total_km <= 1.0 or total_km > MAX_SEG_KM + 15.0:
            verified_sister_cache[ck] = []
            return []
        cand_best = {}  # norm_key -> (km_along, name, freq_score)
        for st_tier, mids in sister_segs.get((a, b_stop), []):
            # Validate all mapped mids in sequence sit cleanly along this exact OSRM line
            pts = []
            valid_seq = True
            prev_km = 0.0
            for m in mids:
                if _norm_key(m) in (_norm_key(a), _norm_key(b_stop)):
                    continue
                mxy = best_xy_for_context(m, (0.5 * (axy[0] + bxy[0]), 0.5 * (axy[1] + bxy[1])), coords_map)
                if not mxy:
                    continue
                dp, akm = snap_to_poly_km(mxy[0], mxy[1], poly, cum)
                if dp > SISTER_POLY_MAX_KM or akm < prev_km - 0.8 or akm <= 0.6 or akm >= total_km - 0.6:
                    valid_seq = False
                    break
                prev_km = max(prev_km, akm)
                pts.append((akm, m, mxy, st_tier))
            if not valid_seq or not pts:
                continue
            for akm, m, mxy, src_tier in pts:
                if tier.startswith("tier1"):
                    # Strict filter: Govt/AC/Express only get major junctions OR >=2 Tier-1 buses
                    if not (is_major_junction(m) or tier1_seg_stops[(a, b_stop)].get(m, 0) >= 2):
                        continue
                nk = _norm_key(m)
                sc_val = (1000 if src_tier.startswith("tier1") else 0) + stop_freq.get(m, 1)
                if nk not in cand_best or sc_val > cand_best[nk][2]:
                    cand_best[nk] = (akm, m, sc_val, mxy)
        # Sort by km along polyline & keep min 1.2 km spacing
        ordered = sorted(cand_best.values(), key=lambda x: x[0])
        picked = []
        for akm, m, sc_val, mxy in ordered:
            if picked and abs(akm - picked[-1][0]) < 1.2:
                if sc_val > picked[-1][2]:
                    picked[-1] = (akm, m, sc_val, mxy, "via-bus")
                continue
            picked.append((akm, m, sc_val, mxy, "via-bus"))
        verified_sister_cache[ck] = picked
        return picked

    def query_highway_fillers(poly, cum, km_lo, km_hi, existing_nk, existing_xys):
        """Find verified roadside stops strictly <= 0.35 km off poly between km_lo and km_hi."""
        if km_hi - km_lo < MIN_RURAL_GAP_KM:
            return []
        cells = set()
        for la, lo in poly:
            gy, gx = int(math.floor(la / 0.1)), int(math.floor(lo / 0.1))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    cells.add((gy + dy, gx + dx))
        cands = []
        for c in cells:
            for item in hw_grid.get(c, []):
                nk = _norm_key(item["name"])
                if not nk or nk in existing_nk:
                    continue
                dp, akm = snap_to_poly_km(item["lat"], item["lon"], poly, cum)
                if dp <= HIGHWAY_SNAP_KM and (km_lo + 1.8) <= akm <= (km_hi - 1.8):
                    cands.append((akm, item["name"], item["rank"], (item["lat"], item["lon"]), dp))
        cands.sort(key=lambda x: (-x[2], x[4]))  # highest confidence / bus-count first, closest to road
        chosen = []
        for akm, nm, rnk, xy, dp in cands:
            nk = _norm_key(nm)
            if nk in existing_nk:
                continue
            if any(abs(akm - c_km) < MIN_STOP_SPACING_KM or rpv.haversine(xy[0], xy[1], c_xy[0], c_xy[1]) < 2.2 for c_km, _, _, c_xy, _ in chosen):
                continue
            if any(rpv.haversine(xy[0], xy[1], exy[0], exy[1]) < 1.6 for exy in existing_xys):
                continue
            existing_nk.add(nk)
            existing_xys.append(xy)
            chosen.append((akm, nm, rnk, xy, "hw-line"))
        chosen.sort(key=lambda x: x[0])
        return chosen

    for b_idx, b in enumerate(buses, 1):
        if b_idx % 1000 == 0:
            print(f"  Processed {b_idx}/{len(buses)} buses (expanded={stats['buses_expanded']})...", flush=True)
        tier = classify_bus(b)
        raw_stops = b.get("stoppages") or []
        if len(raw_stops) < 2:
            continue
        orig_names = [s.get("name", "").strip() for s in raw_stops if s.get("name") and s.get("name").strip()]
        existing_nk = {_norm_key(n) for n in orig_names}
        existing_xys = []
        for n in orig_names:
            xy = coords_map.get(n, [None])[0]
            if xy:
                existing_xys.append(xy)

        new_stop_list = []
        bus_added_via = 0
        bus_added_hw = 0

        # Resolve ordered anchor coordinates for consecutive stops
        anchor_xys = [None] * len(raw_stops)
        prev_ref = None
        for idx, st in enumerate(raw_stops):
            nm = (st.get("name") or "").strip()
            xy = best_xy_for_context(nm, prev_ref, coords_map)
            anchor_xys[idx] = xy
            if xy:
                prev_ref = xy

        # Peel any corrupted/homonym anchor that forces a >12 km off-route triangular detour
        mapped_indices = [idx for idx, xy in enumerate(anchor_xys) if xy]
        last_valid_xy = anchor_xys[mapped_indices[0]] if mapped_indices else None
        for mi in range(1, len(mapped_indices) - 1):
            ic, ix = mapped_indices[mi], mapped_indices[mi + 1]
            cxy, nxy = anchor_xys[ic], anchor_xys[ix]
            if not last_valid_xy or not cxy or not nxy:
                continue
            det = (rpv.haversine(*last_valid_xy, *cxy) + rpv.haversine(*cxy, *nxy) - rpv.haversine(*last_valid_xy, *nxy)) / 2.0
            if det > 12.0:
                anchor_xys[ic] = None
            else:
                last_valid_xy = cxy

        i = 0
        while i < len(raw_stops):
            st_cur = raw_stops[i]
            new_stop_list.append(st_cur)
            if i == len(raw_stops) - 1 or not anchor_xys[i]:
                i += 1
                continue
            # Find next mapped anchor j
            j = i + 1
            while j < len(raw_stops) and not anchor_xys[j]:
                j += 1
            if j >= len(raw_stops) or j > i + 1:
                # Gap contains unmapped stops; keep original intermediate stops in place without inserting inside unmapped sequence
                i += 1
                continue

            a_nm = (raw_stops[i].get("name") or "").strip()
            b_nm = (raw_stops[j].get("name") or "").strip()
            axy, bxy = anchor_xys[i], anchor_xys[j]
            direct_km = rpv.haversine(axy[0], axy[1], bxy[0], bxy[1])
            if direct_km > MAX_SEG_KM or direct_km < 1.5:
                i += 1
                continue
            poly, cum = get_poly_cum(axy, bxy)
            if not poly or not cum:
                i += 1
                continue
            seg_km = cum[-1]
            if seg_km > MAX_SEG_KM + 15.0 or seg_km > direct_km * 1.45 + 6.0:
                i += 1
                continue

            # Collect sister-bus verified stops along A->B
            inserted = []
            for akm, m_nm, sc_val, mxy, src_tag in get_verified_sister_stops(a_nm, b_nm, axy, bxy, poly, cum, tier):
                mnk = _norm_key(m_nm)
                if mnk in existing_nk:
                    continue
                if any(rpv.haversine(mxy[0], mxy[1], exy[0], exy[1]) < 1.2 for exy in existing_xys):
                    continue
                existing_nk.add(mnk)
                existing_xys.append(mxy)
                inserted.append((akm, m_nm, src_tag))
                bus_added_via += 1

            # For Rural buses: fill remaining >= 7.5 km highway stretches between consecutive stops along A->B
            if tier == "tier2_rural":
                pts_km = [(0.0, a_nm, "anc")] + [(x[0], x[1], x[2]) for x in inserted] + [(seg_km, b_nm, "anc")]
                extra_hw = []
                for pi in range(len(pts_km) - 1):
                    k1, k2 = pts_km[pi][0], pts_km[pi + 1][0]
                    for akm, h_nm, _, _, htag in query_highway_fillers(poly, cum, k1, k2, existing_nk, existing_xys):
                        extra_hw.append((akm, h_nm, htag))
                        bus_added_hw += 1
                inserted.extend(extra_hw)
                inserted.sort(key=lambda x: x[0])

            for _, ins_nm, src_tag in inserted:
                new_stop_list.append({
                    "name": ins_nm,
                    "up_time": "",
                    "down_time": "",
                    "inferred": src_tag,
                })
            i += 1

        tot_added = bus_added_via + bus_added_hw
        if tot_added > 0:
            stats["buses_expanded"] += 1
            stats[f"buses_{tier}"] += 1
            stats["stops_added_via_bus"] += bus_added_via
            stats["stops_added_hw_line"] += bus_added_hw
            after_names = [s["name"] for s in new_stop_list]
            sample_obj = {
                "id": b.get("id"),
                "bus_name": b.get("bus_name"),
                "operator": b.get("operator"),
                "bus_type": b.get("bus_type"),
                "tier": tier,
                "route": f"{b.get('origin')} -> {b.get('destination')}",
                "before_count": len(orig_names),
                "after_count": len(after_names),
                "added_via": bus_added_via,
                "added_hw": bus_added_hw,
                "before": orig_names,
                "after": [f"{s['name']}{'*' if s.get('inferred') else ''}" for s in new_stop_list],
            }
            if tier == "tier2_rural" and len(orig_names) <= 8 and len(previews_rural) < 12:
                previews_rural.append(sample_obj)
            elif tier.startswith("tier1") and len(previews_tier1) < 12:
                previews_tier1.append(sample_obj)

            if args.apply:
                for idx2, st2 in enumerate(new_stop_list, 1):
                    st2["no"] = idx2
                b["stoppages"] = new_stop_list
                b["total_stoppages"] = len(new_stop_list)

    PREVIEW_FILE.write_text(
        json.dumps({"stats": dict(stats), "rural_samples": previews_rural, "tier1_samples": previews_tier1}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("\nDRY-RUN / EXPANSION SUMMARY:")
    for k, v in sorted(stats.items()):
        print(f"  {k}: {v}")
    print("\n--- SAMPLE RURAL BUSES (Before -> After; * = inferred on route line) ---")
    for p in previews_rural[:5]:
        print(f"\n[{p['bus_name']}] ({p['route']}) | {p['before_count']} -> {p['after_count']} (+{p['added_via']} via, +{p['added_hw']} hw)")
        print("  BEFORE:", " -> ".join(p["before"]))
        print("  AFTER :", " -> ".join(p["after"]))
    print("\n--- SAMPLE GOVT / AC / EXPRESS BUSES (Major Junctions Only) ---")
    for p in previews_tier1[:5]:
        print(f"\n[{p['bus_name']} | {p['bus_type']}] ({p['route']}) | {p['before_count']} -> {p['after_count']} (+{p['added_via']} major junctions)")
        print("  BEFORE:", " -> ".join(p["before"]))
        print("  AFTER :", " -> ".join(p["after"]))

    if args.apply:
        stops_map = defaultdict(list)
        for b in buses:
            seen_s = set()
            for st in (b.get("stoppages") or []):
                sn = (st.get("name") or "").strip()
                if sn and sn not in seen_s:
                    seen_s.add(sn)
                    stops_map[sn].append(b["id"])
        data["stops"] = {n: {"name": n, "bus_ids": list(dict.fromkeys(ids))} for n, ids in stops_map.items()}
        data.setdefault("meta", {})["total_stops"] = len(data["stops"])
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"\nAPPLIED updated stoppages -> {DATA_FILE} (total_stops={len(data['stops'])})")


if __name__ == "__main__":
    main()
