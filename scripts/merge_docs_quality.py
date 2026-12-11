#!/usr/bin/env python3
"""Safely merge verified high-quality data extracted from the 3 Google Docs into data/busjatri_data.json.

Sources merged (strictly deduplicated & idempotent):
1. doc1 + doc2 Part 5-6 (mytownservice):
   - Adds missing return (down_time) & expands missing stops on existing buses (by reg_no or signature)
   - Adds genuinely new named/registered buses
2. doc3 (Purba Bardhaman District MV Section Official PDFs, 2023-2026):
   - Adds missing rural district UP+DOWN timetable routes (English-normalized)
3. doc2 Part 4 (2025-2026 SBSTC news services):
   - Katakhali -> Durgapur (resumed Nov 2026), Bankura -> Karunamoyee (Volvo 9400), Umarpur <-> Suri
4. doc2 Part 2 (Purba Medinipur official Haldia & Digha SBSTC depot departures, missing trips only)
5. doc2 Part 1 (2022-2023 Purulia village blog departures only, skipping 2017-2019 stale rows & junk headers)
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP = Path(os.environ.get("TMPDIR", "/data/user/0/ai.antigem/files/usr/tmp"))
DATA_PATH = ROOT / "data" / "busjatri_data.json"
EXTRACT_PATH = ROOT / "data-raw" / "docs_quality_extracted.json"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def short_place(s):
    return slug(re.sub(r"\([^)]*\)", "", str(s or ""))) or slug(s)


def norm_reg(r):
    return re.sub(r"[^A-Z0-9]+", "", str(r or "").upper())


def norm_place(s):
    s = re.sub(r"\([^)]*\)", "", str(s or "").lower())
    s = re.sub(r"\b(bus\s*stand|stand|more|mor|bypass|station|depot|terminus|esplanade|dharmatala)\b", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def skel_name(nm):
    s = re.sub(r"\([^)]*\)", " ", str(nm or "").lower())
    s = re.sub(r"\b(ac|non\s*ac|sleeper|express|travels|bus|service|private|govt|paribahan|\d{4})\b", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def to_12h(t):
    t = str(t or "").strip()
    if not t or t in ("—", "-", "--", "N/A"):
        return ""
    m = re.match(r"^(\d{1,2}):(\d{2})(?:\s*(AM|PM))?$", t, re.I)
    if not m:
        return ""
    h, mi = int(m.group(1)), int(m.group(2))
    ap = (m.group(3) or "").upper()
    if mi > 59 or h > 23:
        return ""
    if not ap:
        if h == 0 and mi == 0:
            return ""
        ap = "PM" if h >= 12 else "AM"
        h12 = h % 12 or 12
    else:
        if h < 1 or h > 12:
            return ""
        h12 = h
    return f"{h12}:{mi:02d} {ap}"


def t2min(t):
    t12 = to_12h(t)
    if not t12:
        return None
    m = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)$", t12)
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3)
    if ap == "PM" and h < 12:
        h += 12
    if ap == "AM" and h == 12:
        h = 0
    return h * 60 + mi


def clean_stop_str(name):
    s = str(name or "").strip()
    # Clean known OCR typos & Bengali-only Purba Bardhaman stops
    rep = {
        "কুসুমগ্রাম বাস স্ট্যান্ড": "Kusumgram Bus Stand",
        "মালডাসা": "Maldasa",
        "কাটোয়া": "Katwa",
        "আলিবা বাস স্ট্যান্ড": "Burdwan Alisha Bus Stand",
        "বর্ধমান রেলওয়ে স্টেশন": "Bardhaman Railway Station",
        "বর্ধমান নবাবহাত বান স্ট্যান্ড": "Burdwan Nawabhat Bus Stand",
        "Andel": "Andal",
    }
    if s in rep:
        return rep[s]
    return re.sub(r"\s+", " ", s).strip()


def clean_reg(r):
    r = str(r or "").strip()
    if not r or "not listed" in r.lower():
        return ""
    return norm_reg(r)


def clean_bus_title(nm, orig, dest):
    s = str(nm or "").strip()
    if any("\u0980" <= ch <= "\u09ff" for ch in s):
        bn_map = {"অমিত সোম": "Amit Som", "উম্মে সালমা শেখ": "Ummu Salma"}
        for k, v in bn_map.items():
            if k in s:
                return v
        return f"{orig} – {dest}"
    s = re.sub(r"[\u0980-\u09ff]+", "", s).strip(" -·,")
    return s or f"{orig} – {dest}"


def unique_id(base, used):
    b = re.sub(r"-+", "-", slug(base)).strip("-")[:72]
    if b not in used:
        used.add(b)
        return b
    n = 2
    while f"{b}-{n}" in used:
        n += 1
    cand = f"{b}-{n}"
    used.add(cand)
    return cand


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data["buses"]
    extracted = json.loads(EXTRACT_PATH.read_text(encoding="utf-8"))

    used_ids = {b["id"] for b in buses}
    by_reg = {}
    by_sig = {}
    sbstc_sigs = set()

    for b in buses:
        rk = norm_reg(b.get("reg_no"))
        if rk:
            by_reg[rk] = b
        sig = (skel_name(b.get("bus_name")), norm_place(b.get("origin")), norm_place(b.get("destination")), t2min(b.get("departure_time")))
        by_sig[sig] = b
        if "sbstc" in (str(b.get("operator") or "") + " " + str(b.get("bus_name") or "")).lower():
            dm = t2min(b.get("departure_time"))
            if dm is not None:
                sbstc_sigs.add((norm_place(b.get("origin")), norm_place(b.get("destination")), dm))

    down_upgraded = 0
    stops_expanded = 0
    added_mt = 0
    added_bd = 0
    added_sbstc_news = 0
    added_med = 0
    added_purulia = 0

    # 1. Merge doc1 + doc2 mytownservice upgrades & new buses
    for it in extracted["mytownservice_combined"]["brand_new"]:
        rk = clean_reg(it.get("reg_no"))
        o, d = clean_stop_str(it["origin"]), clean_stop_str(it["destination"])
        dep = it.get("departure_time") or ""
        sig = (skel_name(it["bus_name"]), norm_place(o), norm_place(d), t2min(dep))
        if (rk and rk in by_reg) or sig in by_sig:
            continue
        bname = clean_bus_title(it["bus_name"], o, d)
        is_govt = "sbstc" in bname.lower()
        bid = unique_id(f"{bname}-{short_place(o)}-{short_place(d)}", used_ids)
        rec = {
            "id": bid,
            "bus_name": bname,
            "reg_no": rk,
            "operator": "SBSTC" if is_govt else "Private",
            "bus_type": "Government - NON AC" if is_govt else "Private",
            "origin": o,
            "destination": d,
            "departure_time": dep,
            "arrival_time": it.get("arrival_time") or "",
            "contact_number": "Not Available !",
            "depot_name": "",
            "route": f"{o} - {d}",
            "stoppages": [{"name": clean_stop_str(s["name"]), "up_time": s.get("up_time", ""), "down_time": s.get("down_time", "")} for s in it["stoppages"]],
            "source": "community directory (verified reg)",
            "total_stoppages": len(it["stoppages"]),
        }
        buses.append(rec)
        if rk:
            by_reg[rk] = rec
        by_sig[sig] = rec
        added_mt += 1

    # Re-parse doc1+doc2 combined blocks for upgrade matching (preserving official times)
    from audit_and_extract_docs import parse_mytownservice_blocks
    d1 = (TMP / "doc1.txt").read_text(encoding="utf-8", errors="ignore")
    d2 = (TMP / "doc2.txt").read_text(encoding="utf-8", errors="ignore")
    mt_all = parse_mytownservice_blocks(d1, "doc1") + parse_mytownservice_blocks(d2[d2.find("Part 5 —"):], "doc2")
    for it in mt_all:
        rk = clean_reg(it.get("reg_no"))
        sig = (skel_name(it["bus_name"]), norm_place(it["origin"]), norm_place(it["destination"]), t2min(it.get("departure_time")))
        match = by_reg.get(rk) if rk and rk in by_reg else by_sig.get(sig)
        if not match:
            continue
        cur_stops = match.get("stoppages") or []
        cur_has_down = any(s.get("down_time") for s in cur_stops)
        it_has_down = any(s.get("down_time") for s in it["stoppages"])
        if it_has_down and not cur_has_down and cur_stops:
            dn_by_place = {norm_place(s["name"]): s["down_time"] for s in it["stoppages"] if s.get("down_time")}
            touched = False
            for cs in cur_stops:
                np = norm_place(cs.get("name"))
                if np in dn_by_place and not cs.get("down_time"):
                    cs["down_time"] = dn_by_place[np]
                    touched = True
            if touched:
                down_upgraded += 1
        if len(it["stoppages"]) >= len(cur_stops) + 2 and len(cur_stops) <= 4:
            # Merge fuller stoppages while keeping existing up_time/down_time on matching stops
            old_times = {norm_place(s.get("name")): (s.get("up_time", ""), s.get("down_time", "")) for s in cur_stops}
            merged = []
            for ns in it["stoppages"]:
                snm = clean_stop_str(ns["name"])
                np = norm_place(snm)
                ou, od = old_times.get(np, ("", ""))
                merged.append({
                    "name": snm,
                    "up_time": ou or ns.get("up_time", ""),
                    "down_time": od or ns.get("down_time", ""),
                })
            match["stoppages"] = merged
            match["total_stoppages"] = len(merged)
            stops_expanded += 1

    # 2. Merge doc3 Official Purba Bardhaman MV Section PDFs (2023-2026)
    for it in extracted["purba_bardhaman_official_pdfs"]["brand_new"]:
        stops = [{"name": clean_stop_str(s["name"]), "up_time": s.get("up_time", ""), "down_time": s.get("down_time", "")} for s in it["stoppages"]]
        o, d = stops[0]["name"], stops[-1]["name"]
        dep = it.get("departure_time") or ""
        rk = clean_reg(it.get("reg_no"))
        bname = clean_bus_title(it.get("bus_name"), o, d)
        sig = (skel_name(bname), norm_place(o), norm_place(d), t2min(dep))
        if (rk and rk in by_reg) or sig in by_sig:
            continue
        bid = unique_id(f"bardhaman-{short_place(o)}-{short_place(d)}", used_ids)
        rec = {
            "id": bid,
            "bus_name": bname,
            "reg_no": rk,
            "operator": "Private",
            "bus_type": "Private",
            "origin": o,
            "destination": d,
            "departure_time": dep,
            "arrival_time": it.get("arrival_time") or "",
            "contact_number": "Not Available !",
            "depot_name": "Purba Bardhaman MV",
            "route": f"{o} - {d}",
            "stoppages": stops,
            "source": "Purba Bardhaman MV Section (Official PDF)",
            "total_stoppages": len(stops),
        }
        buses.append(rec)
        if rk:
            by_reg[rk] = rec
        by_sig[sig] = rec
        added_bd += 1

    # 3. Merge doc2 Part 4 SBSTC latest news services (2025-2026)
    news_sbstc = [
        {
            "bus_name": "SBSTC Katakhali-Durgapur",
            "bus_type": "Government - NON AC",
            "origin": "Katakhali",
            "destination": "Durgapur (City Center)",
            "departure_time": "5:20 AM",
            "arrival_time": "11:30 AM",
            "stoppages": [
                {"name": "Katakhali", "up_time": "5:20 AM", "down_time": ""},
                {"name": "Balichak", "up_time": "6:10 AM", "down_time": ""},
                {"name": "Medinipur", "up_time": "7:30 AM", "down_time": "7:00 PM"},
                {"name": "Bishnupur", "up_time": "", "down_time": "4:40 PM"},
                {"name": "Bankura Bypass", "up_time": "", "down_time": "3:45 PM"},
                {"name": "Durgapur (Station)", "up_time": "11:30 AM", "down_time": "2:45 PM"},
                {"name": "Durgapur (City Center)", "up_time": "", "down_time": "2:15 PM"},
            ],
            "source": "SBSTC (news Nov 2026)",
        },
        {
            "bus_name": "SBSTC Volvo 9400 Bankura-Karunamoyee",
            "bus_type": "Government - AC",
            "origin": "Bankura",
            "destination": "Karunamoyee",
            "departure_time": "6:05 AM",
            "arrival_time": "",
            "stoppages": [
                {"name": "Bankura", "up_time": "6:05 AM", "down_time": ""},
                {"name": "Durgapur (City Center)", "up_time": "7:40 AM", "down_time": ""},
                {"name": "Karunamoyee", "up_time": "", "down_time": "4:15 PM"},
            ],
            "source": "SBSTC Volvo 9400 (news schedule)",
        },
        {
            "bus_name": "SBSTC Suri-Umarpur (Morning)",
            "bus_type": "Government - NON AC",
            "origin": "Suri",
            "destination": "Umarpur",
            "departure_time": "4:45 AM",
            "arrival_time": "7:35 AM",
            "stoppages": [
                {"name": "Suri", "up_time": "4:45 AM", "down_time": "10:40 AM"},
                {"name": "Umarpur", "up_time": "7:35 AM", "down_time": "7:45 AM"},
            ],
            "source": "SBSTC (news Nov 2025)",
        },
        {
            "bus_name": "SBSTC Suri-Umarpur (Midday)",
            "bus_type": "Government - NON AC",
            "origin": "Suri",
            "destination": "Umarpur",
            "departure_time": "11:00 AM",
            "arrival_time": "2:00 PM",
            "stoppages": [
                {"name": "Suri", "up_time": "11:00 AM", "down_time": "6:00 PM"},
                {"name": "Umarpur", "up_time": "2:00 PM", "down_time": "3:05 PM"},
            ],
            "source": "SBSTC (news Nov 2025)",
        },
    ]
    for ns in news_sbstc:
        dm = t2min(ns["departure_time"])
        k = (norm_place(ns["origin"]), norm_place(ns["destination"]), dm)
        if k in sbstc_sigs:
            continue
        bid = unique_id(f"sbstc-{short_place(ns['origin'])}-{short_place(ns['destination'])}", used_ids)
        rec = {
            "id": bid,
            "bus_name": ns["bus_name"],
            "reg_no": "",
            "operator": "SBSTC",
            "bus_type": ns["bus_type"],
            "origin": ns["origin"],
            "destination": ns["destination"],
            "departure_time": ns["departure_time"],
            "arrival_time": ns["arrival_time"],
            "contact_number": "Not Available !",
            "depot_name": "",
            "route": f"{ns['origin']} - {ns['destination']}",
            "stoppages": ns["stoppages"],
            "source": ns["source"],
            "total_stoppages": len(ns["stoppages"]),
        }
        buses.append(rec)
        sbstc_sigs.add(k)
        added_sbstc_news += 1

    # 4. Merge missing Haldia + Digha SBSTC depot rows (exact ±10 min dedup against existing SBSTC)
    def has_sbstc_near(o, d, tm_min):
        no, nd = norm_place(o), norm_place(d)
        for eo, ed, em in sbstc_sigs:
            if eo == no and ed == nd and abs(em - tm_min) <= 10:
                return True
        return False

    def parse_med_route(rt):
        clean_rt = re.sub(r"\([^)]*\)", "", rt).replace("–", "-").strip()
        clean_rt = re.sub(r"\s+VIA\s+.*$", "", clean_rt, flags=re.I).strip()
        parts = [p.strip().title() for p in clean_rt.split("-") if p.strip()]
        if len(parts) >= 2:
            return parts[0], parts[-1]
        return "", ""

    for mr in extracted["purba_medinipur_depots"]["rows"]:
        # Check outbound
        uo, ud = parse_med_route(mr["up_route"])
        um = t2min(mr["up_time"])
        if uo and ud and um is not None and not has_sbstc_near(uo, ud, um):
            is_ac = "A/C" in mr["up_route"].upper()
            bid = unique_id(f"sbstc-{short_place(uo)}-{short_place(ud)}", used_ids)
            rec = {
                "id": bid,
                "bus_name": f"SBSTC {uo}-{ud}" + (" AC" if is_ac else ""),
                "reg_no": "",
                "operator": "SBSTC",
                "bus_type": "Government - AC" if is_ac else "Government - NON AC",
                "origin": uo,
                "destination": ud,
                "departure_time": mr["up_time"],
                "arrival_time": "",
                "contact_number": "Not Available !",
                "depot_name": "Haldia Depot",
                "route": f"{uo} - {ud}",
                "stoppages": [{"name": uo, "up_time": mr["up_time"]}, {"name": ud, "up_time": ""}],
                "source": "SBSTC (purbamedinipur.gov.in Haldia Depot)",
                "total_stoppages": 2,
            }
            buses.append(rec)
            sbstc_sigs.add((norm_place(uo), norm_place(ud), um))
            added_med += 1
        # Check return
        do, dd = parse_med_route(mr["dn_route"])
        dm = t2min(mr["dn_time"])
        if do and dd and dm is not None and not has_sbstc_near(do, dd, dm):
            bid = unique_id(f"sbstc-{short_place(do)}-{short_place(dd)}", used_ids)
            rec = {
                "id": bid,
                "bus_name": f"SBSTC {do}-{dd}",
                "reg_no": "",
                "operator": "SBSTC",
                "bus_type": "Government - NON AC",
                "origin": do,
                "destination": dd,
                "departure_time": mr["dn_time"],
                "arrival_time": "",
                "contact_number": "Not Available !",
                "depot_name": "Haldia Depot",
                "route": f"{do} - {dd}",
                "stoppages": [{"name": do, "up_time": mr["dn_time"]}, {"name": dd, "up_time": ""}],
                "source": "SBSTC (purbamedinipur.gov.in Haldia Depot)",
                "total_stoppages": 2,
            }
            buses.append(rec)
            sbstc_sigs.add((norm_place(do), norm_place(dd), dm))
            added_med += 1

    # Digha depot rows
    p2_text = d2[d2.find("SBSTC Digha Depot"):d2.find("Part 3 —")]
    p2_lines = p2_text.splitlines()
    idx_i = 0
    while idx_i < len(p2_lines):
        if p2_lines[idx_i].strip() == "#" and idx_i + 2 < len(p2_lines) and p2_lines[idx_i + 1].strip() == "Destination":
            j = idx_i + 3
            while j + 2 < len(p2_lines):
                snum = p2_lines[j].strip()
                if not snum:
                    j += 1
                    continue
                if not snum.isdigit():
                    break
                dest_raw = re.sub(r"\([^)]*\)", "", p2_lines[j + 1].strip())
                dest_raw = re.sub(r"\s+VIA\s+.*$", "", dest_raw, flags=re.I).strip()
                dest_clean = dest_raw.split("-")[-1].strip().title()
                if dest_clean == "Asansole":
                    dest_clean = "Asansol"
                tm_s = to_12h(p2_lines[j + 2].strip())
                tm_m = t2min(tm_s)
                if dest_clean and tm_m is not None and not has_sbstc_near("Digha", dest_clean, tm_m):
                    bid = unique_id(f"sbstc-digha-{short_place(dest_clean)}", used_ids)
                    rec = {
                        "id": bid,
                        "bus_name": f"SBSTC Digha-{dest_clean}",
                        "reg_no": "",
                        "operator": "SBSTC",
                        "bus_type": "Government - NON AC",
                        "origin": "Digha",
                        "destination": dest_clean,
                        "departure_time": tm_s,
                        "arrival_time": "",
                        "contact_number": "Not Available !",
                        "depot_name": "Digha Depot",
                        "route": f"Digha - {dest_clean}",
                        "stoppages": [{"name": "Digha", "up_time": tm_s}, {"name": dest_clean, "up_time": ""}],
                        "source": "SBSTC (purbamedinipur.gov.in Digha Depot)",
                        "total_stoppages": 2,
                    }
                    buses.append(rec)
                    sbstc_sigs.add((norm_place("Digha"), norm_place(dest_clean), tm_m))
                    added_med += 1
                j += 3
            break
        idx_i += 1

    # 5. Merge clean 2022-2023 Purulia village blog rows (skip junk banner rows)
    for pr in extracted["purulia_village_blogs"]["recent_rows"]:
        rt = pr["route"]
        if any(bad in rt for bad in ("Timetable", "Table", "Responsive", "2023", "Adv")):
            continue
        bname = re.sub(r"[\u0980-\u09ff]+", "", pr["bus_name"]).strip()
        if not bname:
            continue
        if " to " in rt.lower():
            parts = re.split(r"\s+to\s+", rt, maxsplit=1, flags=re.I)
            orig, dest = parts[0].strip(), parts[1].strip()
        else:
            orig = rt.replace("→", "").strip()
            t_low = pr["title"].lower()
            if "arsha to purulia" in t_low or "para to purulia" in t_low or "santaldih to purulia" in t_low:
                dest = "Purulia"
            elif "chepua to manbazar" in t_low:
                dest = "Manbazar"
            else:
                continue
        if not orig or not dest or orig.lower() == dest.lower():
            continue
        dep = pr["departure_time"]
        sig = (skel_name(bname), norm_place(orig), norm_place(dest), t2min(dep))
        if sig in by_sig:
            continue
        bid = unique_id(f"{bname}-{short_place(orig)}-{short_place(dest)}", used_ids)
        rec = {
            "id": bid,
            "bus_name": bname,
            "reg_no": "",
            "operator": "Private",
            "bus_type": "Private",
            "origin": orig,
            "destination": dest,
            "departure_time": dep,
            "arrival_time": "",
            "contact_number": "Not Available !",
            "depot_name": "",
            "route": f"{orig} - {dest}",
            "stoppages": [{"name": orig, "up_time": dep}, {"name": dest, "up_time": ""}],
            "source": "Purulia village timetable (2022-2023)",
            "total_stoppages": 2,
        }
        buses.append(rec)
        by_sig[sig] = rec
        added_purulia += 1

    data.setdefault("meta", {})["total_buses"] = len(buses)
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Merge complete! Total buses={len(buses)} | down_time_upgraded={down_upgraded}, "
        f"stops_expanded={stops_expanded}, added_mytownservice={added_mt}, added_bardhaman={added_bd}, "
        f"added_sbstc_news={added_sbstc_news}, added_medinipur={added_med}, added_purulia_2022_23={added_purulia}"
    )


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    main()
