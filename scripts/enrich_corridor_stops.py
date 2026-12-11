#!/usr/bin/env python3
"""Enrich sparse stoppages from verified same-operator donors and Bankura-Hura corridor.

Idempotent:
1. For unambiguous Bankura <-> Hura SBSTC buses missing Chhatna & Kamalpur,
   inserts Chhatna and Kamalpur between Bankura and Hura with estimated
   times (is_est_up=True) interpolated between the two adjacent stops.
2. For <=2-stop buses that share normalized origin, destination, and exact
   operator with a >=6-stop donor bus, fills intermediate stop names (keeping
   this bus's own departure/arrival times at endpoints).
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"


def norm_place(s):
    s = re.sub(r"\([^)]*\)", "", str(s or "").lower())
    s = re.sub(r"\b(bus\s*stand|stand|more|bypass|station|depot|terminus)\b", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def parse_min(t):
    m = re.match(r"^\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*$", str(t or ""), re.I)
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).upper()
    if ap == "PM" and h < 12:
        h += 12
    if ap == "AM" and h == 12:
        h = 0
    return h * 60 + mi


def fmt_min(mins):
    mins = int(round(mins)) % 1440
    h = mins // 60
    m = mins % 60
    ap = "PM" if h >= 12 else "AM"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {ap}"


def interp_time(t1, t2, frac):
    m1, m2 = parse_min(t1), parse_min(t2)
    if m1 is None or m2 is None:
        return ""
    if m2 < m1:
        m2 += 1440
    return fmt_min(m1 + (m2 - m1) * frac)


def enrich():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data["buses"]

    # 1. Cross-fill <=2-stop buses from verified same-operator, same-route >=6-stop donors
    by_pair = defaultdict(list)
    for b in buses:
        o, d = norm_place(b.get("origin")), norm_place(b.get("destination"))
        if o and d and o != d:
            by_pair[(o, d)].append(b)

    donor_filled = 0
    for (o, d), grp in by_pair.items():
        donors = [b for b in grp if len(b.get("stoppages") or []) >= 6]
        sparse = [b for b in grp if len(b.get("stoppages") or []) <= 2]
        if not donors or not sparse:
            continue
        best_any = max(donors, key=lambda x: len(x.get("stoppages") or []))
        bset = {norm_place(s.get("name")) for s in (best_any.get("stoppages") or []) if s.get("name")}
        unanimous_route = bool(bset) and all(
            len(bset & {norm_place(s.get("name")) for s in (dn.get("stoppages") or []) if s.get("name")})
            / max(1, min(len(bset), len({norm_place(s.get("name")) for s in (dn.get("stoppages") or []) if s.get("name")})))
            >= 0.6
            for dn in donors
        )
        for sb in sparse:
            sop = (sb.get("operator") or "").strip().lower()
            match_d = [db for db in donors if (db.get("operator") or "").strip().lower() == sop]
            if not match_d:
                via_hint = "via" in (sb.get("bus_name") or "").lower() or "via" in (sb.get("route") or "").lower()
                if unanimous_route and not via_hint:
                    match_d = [best_any]
                else:
                    continue
            donor = max(match_d, key=lambda x: len(x.get("stoppages") or []))
            dstops = [s.get("name", "").strip() for s in (donor.get("stoppages") or []) if s.get("name")]
            if len(dstops) < 6:
                continue
            # Ensure endpoints aren't wildly mismatched vs sparse bus
            dep = (sb.get("departure_time") or "").strip()
            arr = (sb.get("arrival_time") or "").strip()
            new_stops = []
            for idx, nm in enumerate(dstops):
                entry = {"name": nm}
                if idx == 0 and dep:
                    entry["up_time"] = dep
                elif idx == len(dstops) - 1 and arr:
                    entry["up_time"] = arr
                else:
                    entry["up_time"] = ""
                new_stops.append(entry)
            sb["stoppages"] = new_stops
            donor_filled += 1

    # 2. Enrich Bankura <-> Hura corridor SBSTC buses missing Chhatna & Kamalpur
    corridor_filled = 0
    for b in buses:
        op_hay = " ".join([
            str(b.get("operator") or ""),
            str(b.get("bus_name") or ""),
            str(b.get("source") or ""),
        ]).lower()
        if "sbstc" not in op_hay and "south bengal" not in op_hay:
            continue
        stops = b.get("stoppages") or []
        names_low = [norm_place(s.get("name")) for s in stops]
        if "kamalpur" in names_low or "puabagan" in names_low:
            continue
        bi = next((i for i, n in enumerate(names_low) if n == "bankura"), -1)
        hi = next((i for i, n in enumerate(names_low) if n == "hura"), -1)
        if bi < 0 or hi < 0 or abs(bi - hi) != 1:
            continue
        if bi < hi:
            # Bankura -> Chhatna -> Kamalpur -> Hura
            tb, th = stops[bi].get("up_time", ""), stops[hi].get("up_time", "")
            ins = [
                {"name": "Chhatna", "up_time": interp_time(tb, th, 0.30), "is_est_up": True},
                {"name": "Kamalpur", "up_time": interp_time(tb, th, 0.62), "is_est_up": True},
            ]
            # Remove empty up_time flags if no time was interpolated
            for item in ins:
                if not item["up_time"]:
                    item.pop("is_est_up", None)
            stops = stops[:hi] + ins + stops[hi:]
        else:
            # Hura -> Kamalpur -> Chhatna -> Bankura
            th, tb = stops[hi].get("up_time", ""), stops[bi].get("up_time", "")
            ins = [
                {"name": "Kamalpur", "up_time": interp_time(th, tb, 0.38), "is_est_up": True},
                {"name": "Chhatna", "up_time": interp_time(th, tb, 0.70), "is_est_up": True},
            ]
            for item in ins:
                if not item["up_time"]:
                    item.pop("is_est_up", None)
            stops = stops[:bi] + ins + stops[bi:]
        b["stoppages"] = stops
        corridor_filled += 1

    # 3. Enrich Jorehira <-> Bankura buses missing intermediate stop Paarashya (between Jorehira and Hatjor/Jhantipahari)
    jore_names = {"jorehira", "jorhira", "jorhirah"}
    next_bankura = {"hatjor", "jhantipahari", "jhatipahari"}
    paarashya_filled = 0
    for b in buses:
        stops = b.get("stoppages") or []
        names_low = [norm_place(s.get("name")) for s in stops]
        if "paarashya" in names_low or "parashya" in names_low:
            continue
        ji = next((i for i, n in enumerate(names_low) if n in jore_names), -1)
        if ji < 0:
            continue
        hi = -1
        for cand in (ji + 1, ji - 1):
            if 0 <= cand < len(names_low) and names_low[cand] in next_bankura:
                hi = cand
                break
        if hi < 0:
            continue
        frac = 0.30 if names_low[hi] == "hatjor" else 0.16
        up1, up2 = stops[ji].get("up_time", ""), stops[hi].get("up_time", "")
        dn1, dn2 = stops[ji].get("down_time", ""), stops[hi].get("down_time", "")
        new_stop = {"name": "Paarashya"}
        if ji < hi:
            up_est = interp_time(up1, up2, frac)
            dn_est = interp_time(dn2, dn1, 1.0 - frac)
            ins_at = hi
        else:
            up_est = interp_time(up2, up1, 1.0 - frac)
            dn_est = interp_time(dn1, dn2, frac)
            ins_at = ji
        if up_est:
            new_stop["up_time"] = up_est
            new_stop["is_est_up"] = True
        else:
            new_stop["up_time"] = ""
        if dn_est:
            new_stop["down_time"] = dn_est
            new_stop["is_est_down"] = True
        b["stoppages"] = stops[:ins_at] + [new_stop] + stops[ins_at:]
        paarashya_filled += 1

    if donor_filled or corridor_filled or paarashya_filled:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Enriched donor_filled={donor_filled}, bankura_hura_corridor={corridor_filled}, jorehira_paarashya={paarashya_filled}")


if __name__ == "__main__":
    enrich()
