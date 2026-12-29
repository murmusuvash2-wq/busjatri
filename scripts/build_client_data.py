#!/usr/bin/env python3
"""Build the small initial browser index and lazy-loaded bus detail payload.

app-index.json is now self-sufficient for search:
- per-bus `sx` = indexes into the shared `sn` stop-name table
- per-bus `ux`/`dx` = up/down times at each stop as minutes (0 = none)
  (js/ux-fixes.js rebuilds b.stoppages with um/dm after load, so search
  covers BOTH directions of every service - return journeys too)
- stops entries keep only {name, nearest_station} (bus_ids were dead weight)

Stop names are whitespace-collapsed (scraped names sometimes contain embedded
newlines), so search and the datalist see one clean spelling.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = json.loads((ROOT / "data" / "busjatri_data.json").read_text(encoding="utf-8"))

sn = []
sn_index = {}

def tidy(n):
    return " ".join(str(n or "").split())

def stop_id(name):
    name = tidy(name)  # collapse newlines / extra spaces
    if name not in sn_index:
        sn_index[name] = len(sn)
        sn.append(name)
    return sn_index[name]

def t2m(t):
    """'7:50 PM' -> minutes past midnight (0 = missing, 1440 = 12:00 AM midnight)."""
    import re as _re
    if not t:
        return 0
    m = _re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)?", str(t), _re.I)
    if not m:
        return 0
    h, mi, ap = int(m.group(1)), int(m.group(2)), (m.group(3) or "").upper()
    if ap == "PM" and h != 12:
        h += 12
    if ap == "AM" and h == 12:
        h = 0
    total = (h % 24) * 60 + mi
    return 1440 if total == 0 else total

search_fields = ("id", "bus_name", "reg_no", "operator", "bus_type", "origin", "destination", "departure_time", "arrival_time", "is_estimated_arrival", "fare")
search_buses = []
for bus in source["buses"]:
    b = {}
    for k in search_fields:
        v = bus.get(k)
        if v is None or v == "" or v == "—" or v is False:
            continue
        b[k] = v
    b["origin"] = tidy(b.get("origin"))
    b["destination"] = tidy(b.get("destination"))
    stop_list = bus.get("stoppages") or []
    sx = [stop_id(s.get("name")) for s in stop_list]
    if sx:
        b["sx"] = sx
        ux = [t2m(s.get("up_time")) for s in stop_list]
        dx = [t2m(s.get("down_time")) for s in stop_list]
        if any(ux):
            b["ux"] = ux
        if any(dx):
            b["dx"] = dx
    elif bus.get("total_stoppages"):
        b["total_stoppages"] = bus["total_stoppages"]
    search_buses.append(b)

stops = {}
for key, s in (source.get("stops") or {}).items():
    ck = tidy(key)
    st = {"name": ck}
    nst = s.get("nearest_station")
    if nst:
        st["nearest_station"] = nst
    stops[ck] = st

_B = source["buses"]
_ROUTES = {((x.get("origin") or "").strip(), (x.get("destination") or "").strip())
           for x in _B if (x.get("origin") or "").strip() and (x.get("destination") or "").strip()}
index = {
    "meta": {**source["meta"], "total_buses": len(_B),
             "total_routes": len(_ROUTES), "total_stops": max(len(stops), len(sn))},
    "sn": sn,
    "buses": search_buses,
    "stops": stops,
}
(ROOT / "data" / "routes-index.json").write_text(json.dumps(source.get("routes") or {}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(ROOT / "data" / "app-index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

from collections import Counter as _Counter

def _slug(s):
    import re as _re
    return _re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")

_CANON_HUB = {
    "esplanade": "Kolkata", "dharmatala": "Kolkata", "babughat": "Kolkata",
    "karunamoyee": "Kolkata", "kolkata": "Kolkata",
    "burdwan": "Bardhaman", "bardhaman": "Bardhaman", "barddhaman": "Bardhaman",
    "alisha": "Bardhaman", "nababhat": "Bardhaman", "tinkonia": "Bardhaman",
    "durgapur": "Durgapur", "durgapur station": "Durgapur", "durgapur city center": "Durgapur",
    "asansol": "Asansol", "raniganj": "Raniganj", "bankura": "Bankura",
    "digha": "Digha", "old digha": "Digha", "new digha": "Digha",
    "howrah": "Howrah", "howrah station": "Howrah",
    "siliguri": "Siliguri", "cooch behar": "Cooch Behar",
    "haldia": "Haldia", "barasat": "Barasat", "bishnupur": "Bishnupur",
    "midnapore": "Midnapore", "medinipur": "Midnapore", "kharagpur": "Kharagpur",
    "bolpur": "Bolpur", "suri": "Suri", "malda": "Malda",
    "berhampore": "Berhampore", "krishnanagar": "Krishnanagar",
}

def _hub_of(name):
    import re as _re
    k = _re.sub(r"\([^)]*\)", " ", str(name or "").lower())
    k = _re.sub(r"\s+", " ", k).strip()
    return _CANON_HUB.get(k, "")

_corridor_buses = _Counter()
for _bus in source["buses"]:
    _seq = []
    for _raw in [_bus.get("origin")] + [s.get("name") for s in (_bus.get("stoppages") or [])] + [_bus.get("destination")]:
        _h = _hub_of(_raw)
        if _h and _h not in _seq:
            _seq.append(_h)
    _seen_pairs = set()
    for _i in range(len(_seq)):
        for _j in range(_i + 1, len(_seq)):
            _pr = (_seq[_i], _seq[_j])
            if _pr not in _seen_pairs:
                _seen_pairs.add(_pr)
                _corridor_buses[_pr] += 1

_top_corridors = []
_used_undir = set()
for (_o, _d), _cnt in _corridor_buses.most_common():
    if _o == _d:
        continue
    # Skip adjacent suburban hop & Durgapur-Raniganj sub-leg so major corridors stay diverse
    if {_o, _d} in ({"Kolkata", "Howrah"}, {"Durgapur", "Raniganj"}):
        continue
    _uk = tuple(sorted((_o, _d)))
    if _uk in _used_undir:
        continue
    _html_ok = (ROOT / "bus-time-table" / f"{_slug(_o)}-to-{_slug(_d)}.html").exists()
    if not _html_ok:
        continue
    _used_undir.add(_uk)
    _top_corridors.append({"from": _o, "to": _d, "n": _cnt})
    if len(_top_corridors) >= 10:
        break

LV_HUBS = ("kolkata", "digha", "burdwan", "siliguri", "bankura")
_lv = {h: [] for h in LV_HUBS}
_lv_seen = {h: set() for h in LV_HUBS}
for b in search_buses:
    bid = b.get("id", "")
    bname = b.get("bus_name", "")
    orig_nm = b.get("origin", "")
    dest_nm = b.get("destination", "")
    orig_slug = _slug(orig_nm)
    sx = b.get("sx") or []
    ux = b.get("ux") or []
    dx = b.get("dx") or []
    for h in LV_HUBS:
        added_up = False
        for k, ix in enumerate(sx):
            if _slug(sn[ix]) != h:
                continue
            tu = ux[k] if k < len(ux) else 0
            td = dx[k] if k < len(dx) else 0
            if tu:
                added_up = True
                h_idx = stop_id(dest_nm)
                dk = (tu, bname.lower().strip(), dest_nm.lower().strip(), 0)
                if dk not in _lv_seen[h]:
                    _lv_seen[h].add(dk)
                    _lv[h].append([bid, bname, h_idx, tu])
            if td:
                h_idx = stop_id(orig_nm)
                dk = (td, bname.lower().strip(), orig_nm.lower().strip(), 1)
                if dk not in _lv_seen[h]:
                    _lv_seen[h].add(dk)
                    _lv[h].append([bid, bname, h_idx, td, 1])
            break
        if not added_up and orig_slug == h:
            tu2 = t2m(b.get("departure_time"))
            if tu2:
                h_idx = stop_id(dest_nm)
                dk = (tu2, bname.lower().strip(), dest_nm.lower().strip(), 0)
                if dk not in _lv_seen[h]:
                    _lv_seen[h].add(dk)
                    _lv[h].append([bid, bname, h_idx, tu2])
for h in LV_HUBS:
    _lv[h].sort(key=lambda r: r[3])

_home = {"meta": index["meta"], "sn": sn,
         "top": _top_corridors,
         "lv": _lv}
(ROOT / "data" / "home-index.json").write_text(json.dumps(_home, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
lite = dict(index)
lite["buses"] = [{k: v for k, v in b.items() if k not in ("sx", "ux", "dx")} for b in search_buses]
(ROOT / "data" / "app-index-lite.json").write_text(json.dumps(lite, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(ROOT / "data" / "bus-details.json").write_text(json.dumps({b["id"]: b for b in source["buses"]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
def bus_shard(bus_id):
    """Return 2-char hex shard name s00..s3f using FNV-1a 32-bit mod 64."""
    h = 0x811C9DC5
    for byte in str(bus_id).encode("utf-8"):
        h = ((h ^ byte) * 0x01000193) & 0xFFFFFFFF
    return f"s{h & 63:02x}"


import shutil
details_dir = ROOT / "data" / "bus-details"
if details_dir.exists():
    shutil.rmtree(details_dir)
details_dir.mkdir(parents=True)
shards = {}
for bus in source["buses"]:
    shards.setdefault(bus_shard(bus["id"]), {})[bus["id"]] = bus
for shard_name, bucket in sorted(shards.items()):
    (details_dir / (shard_name + ".json")).write_text(
        json.dumps(bucket, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
print("Built app-index.json, home-index.json, app-index-lite.json and sharded bus-details")
print("Lite index bytes:", (ROOT / "data" / "app-index-lite.json").stat().st_size)
print("Full index bytes:", (ROOT / "data" / "app-index.json").stat().st_size)
print("Bus-detail shard files:", len(list(details_dir.glob("*.json"))))
print("Legacy bulk detail bytes:", (ROOT / "data" / "bus-details.json").stat().st_size)
