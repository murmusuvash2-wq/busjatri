#!/usr/bin/env python3
"""Deduplicate buses and resolve bidirectional mirror collisions in data/busjatri_data.json.

Four conservative, high-precision passes:
  1. Remove exact ktr-*-1 / *-dn return twins whose base record already carries matching down_time.
  2. Merge exact duplicate records sharing normalized reg_no + departure_time (across stand aliases
     such as Alisha/Nababhat/Tinkonia -> Bardhaman, Esplanade/Dharmatala -> Kolkata).
  3. Merge cross-source same-minute duplicates on identical canonical (origin, dest, dep_time)
     with matching registration tokens, phonetic name skeleton, or generic govt placeholder
     (preserving distinct route numbers such as WBTC AC-5 vs AC-6 and AC vs Non-AC variants).
     Also remove empty-reg partial wbbustimecom sub-route scrapes already covered by a full route.
  4. Strip colliding down_time from records where a separate active reverse-direction record
     with the same reg_no or phonetic name already departs within +-5 min at the return time,
     stopping FWD+RET double cards in stop, single-place, and route searches.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"

STAND_ALIAS = {
    "alisha": "bardhaman",
    "alisa": "bardhaman",
    "alisa bus stand": "bardhaman",
    "alisha bus stand": "bardhaman",
    "alisha stand": "bardhaman",
    "nababhat": "bardhaman",
    "nababhat bus stand": "bardhaman",
    "tinkonia": "bardhaman",
    "tinkonia bus stand": "bardhaman",
    "ullash": "bardhaman",
    "ulla": "bardhaman",
    "bardhaman alisha": "bardhaman",
    "esplanade": "kolkata",
    "dharmatala": "kolkata",
    "babughat": "kolkata",
    "karunamoyee": "karunamoyee",
    "karunamoyee salt lake": "karunamoyee",
    "saltlake karunamoyee": "karunamoyee",
    "haldia township": "haldia",
    "durgachak": "haldia",
    "air port": "airport",
    "airport gate no": "airport",
    "madansole": "modanshola",
    "modanshola": "modanshola",
    "hatibari border": "hatibari",
    "hijli sorif": "hijli",
    "hijli sharif": "hijli",
    "mango": "tatanagar",
    "panskura station": "panskura",
    "panskura bus stand": "panskura",
    "kharagpur station": "kharagpur",
    "medinipur": "midnapore",
    "midnapur": "midnapore",
    "tarakeswar": "tarkeshwar",
    "tarakeshwar": "tarkeshwar",
    "banduan": "bandwan",
    "mougram": "maugram",
    "siuri": "suri",
    "rampurhat bus stand": "rampurhat",
    "asansol bus stand": "asansol",
    "durgapur station": "durgapur",
    "durgapur city center": "durgapur",
    "durgapur city centre": "durgapur",
    "prantika": "durgapur",
    "tncbt siliguri": "siliguri",
    "siliguri tncbt": "siliguri",
}

GOVT_PREFIXES = ("sbstc", "nbstc", "wbtc", "cstc", "ctc", "wbsrtc")


def t2m(t: str | None) -> int | None:
    if not t:
        return None
    m = re.match(r"^\s*(\d{1,2}):(\d{2})\s*(AM|PM)?", str(t), re.I)
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), (m.group(3) or "").upper()
    if ap == "PM" and h != 12:
        h += 12
    if ap == "AM" and h == 12:
        h = 0
    return (h % 24) * 60 + mi


def reg_tokens(reg: str | None) -> list[str]:
    """Extract normalized WB/interstate plate tokens (handles 'WB 67 3747 & WB 67C 2099')."""
    if not reg:
        return []
    parts = re.split(r"[&/,]+|\bor\b", str(reg), flags=re.I)
    out = []
    for part in parts:
        s = re.sub(r"[^A-Z0-9]", "", part.upper())
        s = re.sub(r"TYPE$", "", s)
        if 6 <= len(s) <= 12 and any(ch.isdigit() for ch in s):
            out.append(s)
    return out


def single_reg(reg: str | None) -> str:
    toks = reg_tokens(reg)
    return toks[0] if len(toks) == 1 else ""


def canon_place(p: str | None) -> str:
    raw = str(p or "").lower().strip()
    if not raw:
        return ""
    raw = re.sub(r",.*$", "", raw).strip()
    s_full = re.sub(r"[^a-z0-9]+", " ", raw).strip()
    if s_full in STAND_ALIAS:
        return STAND_ALIAS[s_full]
    s = re.sub(r"\([^)]*\)", " ", raw)
    s = re.sub(r"\b(bus\s*stand|bus\s*terminus|terminus|stand|more|station|crossing|township|gate\s*no\.?\s*\d*|gate\s*\d+|railway\s*st)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return STAND_ALIAS.get(s, s)


def route_code(name: str | None) -> str:
    """Extract govt route code like AC-5, S-3A, E-12, 67A so distinct routes never merge."""
    s = str(name or "").upper()
    m = re.search(r"\b((?:AC|VS|MW|MX|DN|EB|JM|KB|KT|ST|C|E|M|S|T)[-\s]?\d+[A-Z]?)\b", s)
    if m:
        return re.sub(r"[^A-Z0-9]", "", m.group(1))
    m2 = re.match(r"^\s*(\d+[A-Z]?)\b", s)
    return m2.group(1) if m2 else ""


def name_skel(name: str | None) -> str:
    """Phonetic skeleton for Indian bus names (handles Chiranjit/Chiranjeet, Bhawani/Bhabani)."""
    raw = str(name or "")
    m_to = re.match(r"^(.+?)\s+to\s+(.+)$", raw.strip(), re.I)
    if m_to and not raw.strip().lower().startswith(GOVT_PREFIXES):
        raw = m_to.group(1).strip()
    s = re.sub(r"\([^)]*\)", " ", raw.lower())
    s = re.sub(
        r"\b(ac|non\s*ac|sleeper|seater|express|super\s*fast|travels|travel|bus|service|private|govt|paribahan|coach)\b",
        " ",
        s,
    )
    toks = re.findall(r"[a-z]+|\d+[a-z]*", s)
    if not toks:
        return ""
    if toks[0] in GOVT_PREFIXES:
        return toks[0]
    first = toks[0]
    for src, dst in (
        ("ee", "i"),
        ("oo", "u"),
        ("bh", "b"),
        ("chh", "ch"),
        ("dh", "d"),
        ("gh", "g"),
        ("jh", "j"),
        ("kh", "k"),
        ("ph", "p"),
        ("th", "t"),
        ("sh", "s"),
        ("w", "v"),
    ):
        first = first.replace(src, dst)
    first = re.sub(r"(.)\1+", r"\1", first)
    return first


def is_ac(b: dict) -> bool:
    txt = f"{b.get('bus_name','')} {b.get('bus_type','')}".lower()
    return bool(re.search(r"\bac\b|\ba\.c\.", txt)) and "non ac" not in txt and "non-ac" not in txt


def timed_stops(b: dict) -> tuple[int, int]:
    sts = b.get("stoppages") or []
    up = sum(1 for s in sts if (s.get("up_time") or "").strip())
    dn = sum(1 for s in sts if (s.get("down_time") or "").strip())
    return up, dn


def richness(b: dict) -> tuple:
    sts = b.get("stoppages") or []
    up, dn = timed_stops(b)
    bid = str(b.get("id") or "")
    o, de = str(b.get("origin") or ""), str(b.get("destination") or "")
    clean_endpoints = 0 if ("," in o or "," in de or re.search(r"\b(township|gate\s*no|bus\s*stand|railway\s*st)\b", f"{o} {de}", re.I)) else 1
    has_single_reg = 1 if single_reg(b.get("reg_no")) else (0 if reg_tokens(b.get("reg_no")) else -1)
    not_busgo = 0 if bid.startswith("busgo-") else 1
    not_twin = 0 if (bid.endswith("-1") or bid.endswith("-dn")) else 1
    not_stub = 0 if bid.startswith("wbbustimecom-") else 1
    extras = sum(1 for k in ("fare", "arrival_time", "bus_type", "distance_km") if (b.get(k).strip() if isinstance(b.get(k), str) else b.get(k)))
    return (clean_endpoints, not_busgo, not_stub, has_single_reg, not_twin, up * 2 + dn + len(sts), extras, -len(bid))


def merge_into(winner: dict, loser: dict) -> None:
    if not single_reg(winner.get("reg_no")) and single_reg(loser.get("reg_no")):
        winner["reg_no"] = loser["reg_no"]
    elif not reg_tokens(winner.get("reg_no")) and reg_tokens(loser.get("reg_no")):
        winner["reg_no"] = loser["reg_no"]
    for k in ("fare", "bus_type", "distance_km", "frequency"):
        if not winner.get(k) and loser.get(k):
            winner[k] = loser[k]
    if not winner.get("arrival_time") and loser.get("arrival_time"):
        w_sts_pre = winner.get("stoppages") or []
        l_sts_pre = loser.get("stoppages") or []
        if canon_place(winner.get("destination")) == canon_place(loser.get("destination")) and len(l_sts_pre) >= len(w_sts_pre):
            winner["arrival_time"] = loser["arrival_time"]
    w_up, w_dn = timed_stops(winner)
    l_up, l_dn = timed_stops(loser)
    w_sts = winner.get("stoppages") or []
    l_sts = loser.get("stoppages") or []
    if (l_up >= 2 and l_up > w_up and len(l_sts) >= len(w_sts)) or (len(w_sts) == 0 and len(l_sts) > 0):
        winner["stoppages"] = l_sts
        winner["total_stoppages"] = len(l_sts)
    elif w_dn == 0 and l_dn > 0 and len(l_sts) == len(w_sts):
        # Copy matching down_time if stop sequences align
        l_map = {canon_place(s.get("name")): (s.get("down_time") or "") for s in l_sts if (s.get("down_time") or "").strip()}
        for s in w_sts:
            cn = canon_place(s.get("name"))
            if cn in l_map and not (s.get("down_time") or "").strip():
                s["down_time"] = l_map[cn]


def stop_set(b: dict) -> set[str]:
    out = {canon_place(b.get("origin")), canon_place(b.get("destination"))}
    for s in b.get("stoppages") or []:
        c = canon_place(s.get("name"))
        if c:
            out.add(c)
    out.discard("")
    return out


def places_compatible(a: dict, b: dict) -> bool:
    oa, da = canon_place(a.get("origin")), canon_place(a.get("destination"))
    ob, db = canon_place(b.get("origin")), canon_place(b.get("destination"))
    if (oa and db and oa == db) or (da and ob and da == ob):
        return False
    if oa and ob and oa == ob and da and db and da == db:
        return True
    if (oa and ob and oa == ob) or (da and db and da == db):
        sa, sb = stop_set(a), stop_set(b)
        if len(sa & sb) >= 2:
            return True
        if name_skel(a.get("bus_name")) == name_skel(b.get("bus_name")) and name_skel(a.get("bus_name")):
            return True
    return len(stop_set(a) & stop_set(b)) >= 3


def deduplicate(data: dict) -> tuple[dict, dict]:
    buses = list(data.get("buses") or [])
    stats = defaultdict(int)
    by_id = {b["id"]: b for b in buses}
    removed_ids: set[str] = set()

    # Pass 0: Confirmed user-verified merges (e.g. WB67A8830 Madan Mohan 8:05 AM Jorehira)
    mm_full = by_id.get("madan-mohan-genubala-sutaboi-dishergarh")
    mm_part = by_id.get("madan-mohan-bankura-dishergarh-897")
    if mm_full and mm_part:
        p_times = {canon_place(s.get("name")): (s.get("up_time") or "").strip() for s in (mm_part.get("stoppages") or []) if (s.get("up_time") or "").strip()}
        for s in mm_full.get("stoppages") or []:
            cn = canon_place(s.get("name"))
            if cn == "jorehira":
                s["up_time"] = p_times.get("jorehira", "8:05 AM")
            elif cn == "saltora" and p_times.get("saltora"):
                s["up_time"] = p_times["saltora"]
            elif cn == "tiluri" and p_times.get("tiluri"):
                s["up_time"] = p_times["tiluri"]
            elif cn == "madhukunda" and s.get("up_time") == "9:10 AM":
                s["up_time"] = ""
            elif cn == "dishergarh" and not (s.get("up_time") or "").strip():
                s["up_time"] = mm_part.get("arrival_time") or "9:40 AM"
        removed_ids.add(mm_part["id"])
        stats["pass0_verified_merged"] += 1

    # Pass 1: Remove exact ktr-*-1 / *-dn twins whose base already carries down_time
    for b in buses:
        bid = str(b.get("id") or "")
        base = None
        if bid.startswith("ktr-") and bid.endswith("-1"):
            base = by_id.get(bid[:-2])
        elif bid.endswith("-dn"):
            base = by_id.get(bid[:-3])
        if not base:
            continue
        b_up, _ = timed_stops(b)
        _, base_dn = timed_stops(base)
        if base_dn > 0 and (b_up <= base_dn + 2):
            merge_into(base, b)
            removed_ids.add(bid)
            stats["pass1_twin_removed"] += 1

    buses = [b for b in buses if b["id"] not in removed_ids]

    # Pass 2: Merge exact (single_reg, depMin) duplicates across sources/stand aliases
    by_reg_dep: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for b in buses:
        rn = single_reg(b.get("reg_no"))
        dm = t2m(b.get("departure_time"))
        if rn and dm is not None:
            by_reg_dep[(rn, dm)].append(b)

    pass2_drop: set[str] = set()
    for _key, grp in by_reg_dep.items():
        if len(grp) < 2:
            continue
        grp_sorted = sorted(grp, key=richness, reverse=True)
        kept: list[dict] = []
        for cand in grp_sorted:
            merged = False
            for w in kept:
                if places_compatible(w, cand):
                    merge_into(w, cand)
                    pass2_drop.add(cand["id"])
                    stats["pass2_reg_dep_merged"] += 1
                    merged = True
                    break
            if not merged:
                kept.append(cand)

    buses = [b for b in buses if b["id"] not in pass2_drop]

    # Pass 2b: Cross-source same single_reg + same forward stop order + close/same trip times
    by_reg_cross: dict[str, list[dict]] = defaultdict(list)
    for b in buses:
        rn = single_reg(b.get("reg_no"))
        if rn:
            by_reg_cross[rn].append(b)

    pass2b_drop: set[str] = set()
    for _rn, grp in by_reg_cross.items():
        if len(grp) < 2:
            continue
        grp_sorted = sorted(grp, key=richness, reverse=True)
        kept: list[dict] = []
        for cand in grp_sorted:
            merged = False
            for w in kept:
                if w.get("source") == cand.get("source"):
                    continue
                sta = list(dict.fromkeys(canon_place(s.get("name")) for s in (w.get("stoppages") or []) if s.get("name")))
                stb = list(dict.fromkeys(canon_place(s.get("name")) for s in (cand.get("stoppages") or []) if s.get("name")))
                com = [x for x in sta if x in set(stb)]
                if len(com) < 3:
                    continue
                idx_b = [stb.index(x) for x in com]
                if not all(idx_b[k] < idx_b[k + 1] for k in range(len(idx_b) - 1)):
                    continue
                dw, dc = t2m(w.get("departure_time")), t2m(cand.get("departure_time"))
                aw, ac = t2m(w.get("arrival_time")), t2m(cand.get("arrival_time"))
                dep_diff = abs(dw - dc) if (dw is not None and dc is not None) else None
                arr_diff = abs(aw - ac) if (aw is not None and ac is not None) else None
                same_dep = dep_diff is not None and dep_diff <= 15
                same_arr = arr_diff is not None and arr_diff <= 10 and (dep_diff is None or dep_diff <= 45)
                one_untimed = (dw is None or dc is None)
                if same_dep or same_arr or one_untimed:
                    merge_into(w, cand)
                    pass2b_drop.add(cand["id"])
                    stats["pass2b_reg_cross_merged"] += 1
                    merged = True
                    break
            if not merged:
                kept.append(cand)

    buses = [b for b in buses if b["id"] not in pass2b_drop]

    # Pass 3: Merge cross-source exact (canon_origin, canon_dest, depMin) & sub-route wbbustimecom stubs
    by_od_dep: dict[tuple[str, str, int], list[dict]] = defaultdict(list)
    for b in buses:
        o, de = canon_place(b.get("origin")), canon_place(b.get("destination"))
        dm = t2m(b.get("departure_time"))
        if o and de and dm is not None:
            by_od_dep[(o, de, dm)].append(b)

    pass3_drop: set[str] = set()
    for _key, grp in by_od_dep.items():
        if len(grp) < 2:
            continue
        grp_sorted = sorted(grp, key=richness, reverse=True)
        kept: list[dict] = []
        for cand in grp_sorted:
            merged = False
            for w in kept:
                rc_w, rc_c = route_code(w.get("bus_name")), route_code(cand.get("bus_name"))
                if rc_w and rc_c and rc_w != rc_c:
                    continue
                sk_w, sk_c = name_skel(w.get("bus_name")), name_skel(cand.get("bus_name"))
                if not sk_w or sk_w != sk_c:
                    # Also allow exact govt operator match when one is generic ('SBSTC' with empty reg)
                    w_govt = sk_w in GOVT_PREFIXES
                    c_govt = sk_c in GOVT_PREFIXES
                    if not (w_govt and c_govt and sk_w == sk_c):
                        continue
                # Preserve distinct AC vs Non-AC govt variants unless one is a bare single-word placeholder ('SBSTC'/'NBSTC')
                if sk_w in GOVT_PREFIXES and is_ac(w) != is_ac(cand):
                    bare_w = (w.get("bus_name") or "").strip().lower() in GOVT_PREFIXES
                    bare_c = (cand.get("bus_name") or "").strip().lower() in GOVT_PREFIXES
                    if not (bare_w or bare_c):
                        continue
                toks_w, toks_c = set(reg_tokens(w.get("reg_no"))), set(reg_tokens(cand.get("reg_no")))
                # Merge if plates overlap, or same phonetic name on identical route+time (one missing plate or spelling variant), or both govt identical corridor+time
                same_or_empty_plate = (
                    bool(toks_w & toks_c)
                    or not toks_w
                    or not toks_c
                    or sk_w in GOVT_PREFIXES
                    or (len(toks_w) > 1 or len(toks_c) > 1)
                    or (sk_w == sk_c and rc_w == rc_c)
                )
                # Guard: if BOTH have distinct valid single plates AND different normalized token sets, keep only if multi-plate bundle or exact same bus spelling (e.g. Chiranjit/Chiranjeet where one was typoed in reg? Check carefully: only merge diff valid single plates if multi-reg bundle!)
                if toks_w and toks_c and not (toks_w & toks_c):
                    # Different valid registration plates (e.g. Maa Bhawani WB33D5389 vs Maa Bhabani WB33C6832) could be two twin buses OR twin permits — only drop multi-plate bundle if overlapping, wait if Chiranjeet WB433535 vs Joy Mata Di WB37D3015/C3015 keep distinct plates unless multi-plate!
                    continue
                if same_or_empty_plate:
                    merge_into(w, cand)
                    pass3_drop.add(cand["id"])
                    stats["pass3_od_dep_merged"] += 1
                    merged = True
                    break
            if not merged:
                kept.append(cand)

    # Pass 3b: Empty-reg partial sub-route stubs (e.g. wbbustimecom-*) inside full routes of same name + depMin
    by_o_dep: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for b in buses:
        if b["id"] in pass3_drop:
            continue
        o = canon_place(b.get("origin"))
        dm = t2m(b.get("departure_time"))
        if o and dm is not None:
            by_o_dep[(o, dm)].append(b)

    for b in buses:
        if b["id"] in pass3_drop:
            continue
        if reg_tokens(b.get("reg_no")):
            continue
        if not str(b.get("id") or "").startswith("wbbustime"):
            continue
        o, de = canon_place(b.get("origin")), canon_place(b.get("destination"))
        dm = t2m(b.get("departure_time"))
        sk = name_skel(b.get("bus_name"))
        if not (o and de and dm is not None and sk):
            continue
        for full in by_o_dep.get((o, dm), []):
            if full["id"] == b["id"] or full["id"] in pass3_drop:
                continue
            if name_skel(full.get("bus_name")) != sk:
                continue
            if de in stop_set(full) and len(full.get("stoppages") or []) >= len(b.get("stoppages") or []):
                pass3_drop.add(b["id"])
                stats["pass3b_subroute_stub_removed"] += 1
                break

    buses = [b for b in buses if b["id"] not in pass3_drop]

    # Pass 3c: Remove untimed duplicate stubs when a timed bus with identical (name_skel, route_code, canon_o, canon_d) exists
    by_od_name: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    for b in buses:
        o, de = canon_place(b.get("origin")), canon_place(b.get("destination"))
        sk = name_skel(b.get("bus_name"))
        rc = route_code(b.get("bus_name"))
        if o and de and sk:
            by_od_name[(o, de, sk, rc)].append(b)

    pass3c_drop: set[str] = set()
    for _key, grp in by_od_name.items():
        if len(grp) < 2:
            continue
        timed = [b for b in grp if t2m(b.get("departure_time")) is not None]
        untimed = [b for b in grp if t2m(b.get("departure_time")) is None]
        if not (timed and untimed):
            continue
        for u in untimed:
            u_toks = set(reg_tokens(u.get("reg_no")))
            u_digits = re.sub(r"\D", "", str(u.get("reg_no") or ""))[-4:]
            matched_w = None
            if len(timed) == 1 and not u_toks and not u_digits:
                matched_w = timed[0]
            elif u_digits:
                for t in timed:
                    t_digits = re.sub(r"\D", "", str(t.get("reg_no") or ""))[-4:]
                    if t_digits == u_digits:
                        matched_w = t
                        break
            if matched_w:
                merge_into(matched_w, u)
                pass3c_drop.add(u["id"])
                stats["pass3c_untimed_stub_removed"] += 1

    buses = [b for b in buses if b["id"] not in pass3c_drop]

    # Pass 3d: Exact untimed city/govt route duplicate collapse (same normalized bus_name & O->D stops as a timed bus)
    def _p3d_place(v):
        x = canon_place(v)
        x = re.sub(r"\b(depot|bus\s*stand|station|stn|chapadali|more|terminal)\b", " ", x)
        return re.sub(r"[^a-z0-9]", "", x)

    def _p3d_stops(bus):
        return {_p3d_place(s.get("name")) for s in (bus.get("stoppages") or []) if _p3d_place(s.get("name"))}

    timed_by_norm_name: dict[str, list[dict]] = defaultdict(list)
    for b in buses:
        if t2m(b.get("departure_time")) is not None:
            nk = re.sub(r"[^a-z0-9]", "", str(b.get("bus_name") or "").lower())
            if nk:
                timed_by_norm_name[nk].append(b)

    pass3d_drop: set[str] = set()
    for b in buses:
        if t2m(b.get("departure_time")) is not None:
            continue
        nk = re.sub(r"[^a-z0-9]", "", str(b.get("bus_name") or "").lower())
        if not nk:
            continue
        bo, bd = _p3d_place(b.get("origin")), _p3d_place(b.get("destination"))
        if not (bo and bd):
            continue
        b_reg = reg_tokens(b.get("reg_no"))
        sb = _p3d_stops(b)
        for t in timed_by_norm_name.get(nk, []):
            if t["id"] == b["id"]:
                continue
            to, td = _p3d_place(t.get("origin")), _p3d_place(t.get("destination"))
            if bo != to or bd != td:
                continue
            t_reg = reg_tokens(t.get("reg_no"))
            # Never merge two distinct known vehicle registrations
            if b_reg and t_reg and not (set(b_reg) & set(t_reg)):
                continue
            st = _p3d_stops(t)
            if not sb or not st:
                continue
            ov = len(sb & st) / max(1, min(len(sb), len(st)))
            if ov >= 0.75:
                # Preserve WBTC/Govt classification when timed peer has placeholder '—' / 'Private'
                if (t.get("operator") or "").strip() in ("", "—", "Private") and (b.get("operator") or "").strip() not in ("", "—"):
                    t["operator"] = b["operator"]
                if "private" in (t.get("bus_type") or "").lower() and "government" in (b.get("bus_type") or "").lower():
                    t["bus_type"] = b["bus_type"]
                if (t.get("arrival_time") or "").strip() and (t.get("arrival_time") or "").strip() == (t.get("departure_time") or "").strip():
                    t["arrival_time"] = ""
                merge_into(t, b)
                pass3d_drop.add(b["id"])
                stats["pass3d_untimed_city_dup_removed"] += 1
                break

    buses = [b for b in buses if b["id"] not in pass3d_drop]

    # Pass 4: Strip colliding down_time where a separate active reverse record exists within +-5 min
    by_reg: dict[str, list[dict]] = defaultdict(list)
    by_skel: dict[str, list[dict]] = defaultdict(list)
    for b in buses:
        for t in reg_tokens(b.get("reg_no")):
            by_reg[t].append(b)
        sk = name_skel(b.get("bus_name"))
        if sk and sk not in GOVT_PREFIXES:
            by_skel[sk].append(b)

    for b in buses:
        sts = b.get("stoppages") or []
        downs = [t2m(s.get("down_time")) for s in sts]
        down_vals = [x for x in downs if x is not None]
        if not down_vals:
            continue
        ret_dep = down_vals[-1] if len(down_vals) >= 2 and abs(down_vals[-1] - down_vals[0]) > 0 else down_vals[0]
        # Notice: stoppages list goes origin->dest, so return journey starts at LAST stop's down_time OR first stop if stored in reverse
        cand_times = {down_vals[0], down_vals[-1]}
        bo, bd = canon_place(b.get("origin")), canon_place(b.get("destination"))
        peers = []
        for t in reg_tokens(b.get("reg_no")):
            peers.extend(by_reg.get(t, []))
        sk = name_skel(b.get("bus_name"))
        if sk and sk not in GOVT_PREFIXES:
            peers.extend(by_skel.get(sk, []))

        collided = False
        for p in peers:
            if p["id"] == b["id"]:
                continue
            po, pd = canon_place(p.get("origin")), canon_place(p.get("destination"))
            # Check reverse direction match
            rev_dir = (po and bd and po == bd) or (pd and bo and pd == bo) or (bd in stop_set(p) and bo in stop_set(p))
            if not rev_dir:
                continue
            pdm = t2m(p.get("departure_time"))
            if pdm is not None and any(abs(pdm - ct) <= 5 for ct in cand_times):
                # Require reg match if both have reg tokens, OR same phonetic name
                t_b, t_p = set(reg_tokens(b.get("reg_no"))), set(reg_tokens(p.get("reg_no")))
                if (t_b & t_p) or not t_b or not t_p or sk == name_skel(p.get("bus_name")):
                    collided = True
                    break
        if collided:
            for s in sts:
                if s.get("down_time"):
                    s["down_time"] = ""
            stats["pass4_down_time_stripped"] += 1

    # Recompute meta counts cleanly
    out_data = dict(data)
    out_data["buses"] = buses
    routes_set = {
        ((x.get("origin") or "").strip(), (x.get("destination") or "").strip())
        for x in buses
        if (x.get("origin") or "").strip() and (x.get("destination") or "").strip()
    }
    meta = dict(data.get("meta") or {})
    meta["total_buses"] = len(buses)
    meta["total_routes"] = len(routes_set)
    out_data["meta"] = meta
    return out_data, dict(stats)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    before = len(raw.get("buses") or [])
    cleaned, stats = deduplicate(raw)
    after = len(cleaned["buses"])
    print(f"Buses: {before} -> {after} (-{before - after})")
    for k, v in sorted(stats.items()):
        print(f"  {k}: {v}")
    if not args.dry_run:
        DATA_PATH.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {DATA_PATH}")


if __name__ == "__main__":
    main()
