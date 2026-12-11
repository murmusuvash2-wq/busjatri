#!/usr/bin/env python3
"""Parse, clean, deduplicate and cross-check all 3 shared Google Docs against data/busjatri_data.json.

Reads:
  $TMPDIR/doc1.txt (mytownservice #38..655)
  $TMPDIR/doc2.txt (Purulia village blogs, Purba Medinipur depots, SBSTC/NBSTC boards, SBSTC news, mytownservice #1..220)
  $TMPDIR/doc3.txt (Purba Bardhaman MV Section official PDFs 2023-2026)

Writes:
  data-raw/docs_quality_extracted.json  (clean structured buckets + upgrade matches)
Prints a complete quality & overlap audit. Does NOT alter busjatri_data.json.
"""
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP = Path(os.environ.get("TMPDIR", "/data/user/0/ai.antigem/files/usr/tmp"))
DATA_PATH = ROOT / "data" / "busjatri_data.json"
OUT_PATH = ROOT / "data-raw" / "docs_quality_extracted.json"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def norm_reg(r):
    return re.sub(r"[^A-Z0-9]+", "", str(r or "").upper())


def norm_place(s):
    s = re.sub(r"\([^)]*\)", "", str(s or "").lower())
    s = re.sub(r"\b(bus\s*stand|stand|more|mor|bypass|station|depot|terminus|esplanade|dharmatala)\b", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def skel_name(nm):
    s = str(nm or "").lower()
    s = re.sub(r"\([^)]*\)", " ", s)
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


def parse_mytownservice_blocks(text, source_tag):
    """Parse numbered stop-table blocks (from doc1 and doc2 Parts 5-6)."""
    lines = [l.rstrip("\r") for l in text.splitlines()]
    blocks = []
    cur = None

    def flush():
        nonlocal cur
        if cur:
            blocks.append(cur)
            cur = None

    i = 0
    n = len(lines)
    head_re = re.compile(r"^\ufeff?(\d+)\.\s+(.+)$")
    while i < n:
        s = lines[i].strip()
        if s.startswith("____") or s.startswith("Part "):
            flush()
            i += 1
            continue
        mh = head_re.match(s)
        if mh and ("—" in mh.group(2) or "-" in mh.group(2)):
            flush()
            cur = {"title": mh.group(2).strip(), "reg": "", "via": "", "rows": [], "src": source_tag}
            i += 1
            continue
        if cur:
            if s.startswith("* Registration:"):
                cur["reg"] = s.split(":", 1)[1].strip()
            elif s.startswith("* Via:"):
                cur["via"] = s.split(":", 1)[1].strip()
            elif s == "#" and i + 3 < n and lines[i + 1].strip() == "Stop":
                # Table rows start after #, Stop, UP, DOWN
                j = i + 4
                while j + 3 < n:
                    idx_s = lines[j].strip()
                    if not idx_s:
                        j += 1
                        continue
                    if not idx_s.isdigit():
                        break
                    st_nm = lines[j + 1].strip()
                    up_s = to_12h(lines[j + 2].strip())
                    dn_s = to_12h(lines[j + 3].strip())
                    if st_nm:
                        cur["rows"].append({"name": st_nm, "up_time": up_s, "down_time": dn_s})
                    j += 4
                i = j
                continue
        i += 1
    flush()

    clean = []
    for b in blocks:
        rows = b["rows"]
        if len(rows) < 2:
            continue
        parts = b["title"].split("—", 1)
        bname = parts[0].strip()
        if bname.lower() == "unnamed":
            bname = ""
        # Require either valid registration OR non-empty bus name + >=2 stops with >=1 time
        has_time = any(r["up_time"] or r["down_time"] for r in rows)
        if not has_time:
            continue
        origin = rows[0]["name"]
        dest = rows[-1]["name"]
        if not origin or not dest or origin.lower() == dest.lower():
            continue
        dep = rows[0]["up_time"] or next((r["up_time"] for r in rows if r["up_time"]), "")
        arr = rows[-1]["up_time"] if rows[-1]["up_time"] else ""
        if not bname:
            bname = f"{origin} – {dest}"
        clean.append({
            "bus_name": bname,
            "reg_no": b["reg"],
            "origin": origin,
            "destination": dest,
            "departure_time": dep,
            "arrival_time": arr,
            "stoppages": rows,
            "via_bn": b["via"],
            "source_doc": b["src"],
        })
    return clean


def parse_doc3_bardhaman(text):
    """Parse Purba Bardhaman MV Section official PDF schedules from doc3."""
    lines = [l.rstrip("\r") for l in text.splitlines()]
    blocks = []
    cur = None
    head_re = re.compile(r"^\ufeff?(\d+)\.\s+(.+→.+)$")
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        mh = head_re.match(s)
        if mh:
            if cur:
                blocks.append(cur)
            cur = {"title": mh.group(2).strip(), "notice": "", "reg": "", "permit": "", "operator": "", "rows": []}
            i += 1
            continue
        if cur:
            if s.startswith("* Notice date:"):
                cur["notice"] = s.split(":", 1)[1].strip()
            elif s.startswith("* Vehicle:"):
                cur["reg"] = s.split(":", 1)[1].strip()
            elif s.startswith("* Permit:"):
                cur["permit"] = s.split(":", 1)[1].strip()
            elif s.startswith("* Operator:"):
                cur["operator"] = s.split(":", 1)[1].strip()
            elif s == "#" and i + 3 < n and lines[i + 1].strip() == "Stop":
                j = i + 4
                while j + 3 < n:
                    idx_s = lines[j].strip()
                    if not idx_s:
                        j += 1
                        continue
                    if not idx_s.isdigit():
                        break
                    st_nm = lines[j + 1].strip()
                    up_s = to_12h(lines[j + 2].strip())
                    dn_s = to_12h(lines[j + 3].strip())
                    if st_nm:
                        cur["rows"].append({"name": st_nm, "up_time": up_s, "down_time": dn_s})
                    j += 4
                i = j
                continue
        i += 1
    if cur:
        blocks.append(cur)

    clean = []
    seen = set()
    for b in blocks:
        rows = b["rows"]
        if len(rows) < 2:
            continue
        if not any(r["up_time"] or r["down_time"] for r in rows):
            continue
        origin, dest = rows[0]["name"], rows[-1]["name"]
        dep = rows[0]["up_time"] or next((r["up_time"] for r in rows if r["up_time"]), "")
        arr = rows[-1]["up_time"] if rows[-1]["up_time"] else ""
        # Deduplicate repeated sample #71-79 at top vs main body
        dk = (norm_reg(b["reg"]), slug(origin), slug(dest), dep, tuple((r["name"], r["up_time"], r["down_time"]) for r in rows))
        if dk in seen:
            continue
        seen.add(dk)
        clean.append({
            "bus_name": b["operator"].split(",")[0].strip() if b["operator"] else f"{origin} – {dest}",
            "reg_no": b["reg"],
            "permit": b["permit"],
            "notice_date": b["notice"],
            "origin": origin,
            "destination": dest,
            "departure_time": dep,
            "arrival_time": arr,
            "stoppages": rows,
            "source_doc": "doc3_bardhaman_official_pdf",
        })
    return clean


def parse_doc2_sections(text):
    """Parse Purulia village blogs (Part 1), Purba Medinipur depots (Part 2), and SBSTC news (Part 4)."""
    lines = [l.rstrip("\r") for l in text.splitlines()]
    n = len(lines)

    # Boundaries
    p1_s = text.find("Part 1 —")
    p2_s = text.find("Part 2 —")
    p3_s = text.find("Part 3 —")
    p4_s = text.find("Part 4 —")
    p5_s = text.find("Part 5 —")

    # Part 1: Purulia village blogs
    p1_lines = text[p1_s:p2_s].splitlines()
    purulia_rows = []
    cur_src = ""
    cur_title = ""
    i = 0
    while i < len(p1_lines):
        s = p1_lines[i].strip()
        if re.match(r"^\d+\.\s+.+", s):
            cur_title = re.sub(r"^\d+\.\s+", "", s).strip()
        elif s.startswith("Source:"):
            cur_src = s.split(":", 1)[1].strip()
        elif s == "#" and i + 3 < len(p1_lines) and p1_lines[i + 1].strip() == "Departure":
            j = i + 4
            while j + 3 < len(p1_lines):
                idx_s = p1_lines[j].strip()
                if not idx_s:
                    j += 1
                    continue
                if not idx_s.isdigit():
                    break
                dep = to_12h(p1_lines[j + 1].strip())
                bus = re.sub(r"\([^)]*\)", "", p1_lines[j + 2].strip()).strip()
                route = p1_lines[j + 3].strip()
                if dep and bus:
                    purulia_rows.append({"departure_time": dep, "bus_name": bus, "route": route, "title": cur_title, "source_url": cur_src})
                j += 4
            i = j
            continue
        i += 1

    # Part 2: Purba Medinipur depots (Haldia + Digha)
    p2_lines = text[p2_s:p3_s].splitlines()
    med_rows = []
    i = 0
    while i < len(p2_lines):
        s = p2_lines[i].strip()
        if s == "#" and i + 4 < len(p2_lines) and "Route (UP)" in p2_lines[i + 1]:
            j = i + 5
            while j + 4 < len(p2_lines):
                idx_s = p2_lines[j].strip()
                if not idx_s:
                    j += 1
                    continue
                if not idx_s.isdigit():
                    break
                med_rows.append({
                    "up_route": p2_lines[j + 1].strip(),
                    "up_time": to_12h(p2_lines[j + 2].strip()),
                    "dn_route": p2_lines[j + 3].strip(),
                    "dn_time": to_12h(p2_lines[j + 4].strip()),
                })
                j += 5
            i = j
            continue
        i += 1

    return purulia_rows, med_rows


def main():
    d1 = (TMP / "doc1.txt").read_text(encoding="utf-8", errors="ignore")
    d2 = (TMP / "doc2.txt").read_text(encoding="utf-8", errors="ignore")
    d3 = (TMP / "doc3.txt").read_text(encoding="utf-8", errors="ignore")

    mt1 = parse_mytownservice_blocks(d1, "doc1_mytownservice")
    p5_s = d2.find("Part 5 —")
    mt2 = parse_mytownservice_blocks(d2[p5_s:], "doc2_mytownservice")
    # Deduplicate combined mytownservice across doc1 + doc2 Part 5/6
    mt_uniq = {}
    for item in mt1 + mt2:
        rk = norm_reg(item["reg_no"])
        k = rk if rk else (skel_name(item["bus_name"]), norm_place(item["origin"]), norm_place(item["destination"]), item["departure_time"])
        if k not in mt_uniq or len(item["stoppages"]) > len(mt_uniq[k]["stoppages"]):
            mt_uniq[k] = item
    mt_list = list(mt_uniq.values())

    bd_list = parse_doc3_bardhaman(d3)
    purulia_rows, med_rows = parse_doc2_sections(d2)

    # Cross-check against existing busjatri_data.json
    existing = json.loads(DATA_PATH.read_text(encoding="utf-8"))["buses"]
    by_reg = {}
    by_sig = {}
    for b in existing:
        rk = norm_reg(b.get("reg_no"))
        if rk:
            by_reg[rk] = b
        sig = (skel_name(b.get("bus_name")), norm_place(b.get("origin")), norm_place(b.get("destination")), t2min(b.get("departure_time")))
        by_sig[sig] = b

    def classify_stop_buses(items):
        new_items, upgrade_reg, upgrade_down, upgrade_stops, already_full = [], [], [], [], []
        for it in items:
            rk = norm_reg(it.get("reg_no"))
            sig = (skel_name(it.get("bus_name")), norm_place(it.get("origin")), norm_place(it.get("destination")), t2min(it.get("departure_time")))
            match = by_reg.get(rk) if rk and rk in by_reg else by_sig.get(sig)
            if not match:
                new_items.append(it)
            else:
                can_reg = bool(rk and not norm_reg(match.get("reg_no")))
                ex_has_down = any(s.get("down_time") for s in (match.get("stoppages") or []))
                it_has_down = any(s.get("down_time") for s in it["stoppages"])
                can_down = it_has_down and not ex_has_down
                can_stops = len(it["stoppages"]) > len(match.get("stoppages") or [])
                if can_reg:
                    upgrade_reg.append((match["id"], it))
                if can_down:
                    upgrade_down.append((match["id"], it))
                if can_stops:
                    upgrade_stops.append((match["id"], it))
                if not (can_reg or can_down or can_stops):
                    already_full.append(match["id"])
        return {
            "total_parsed": len(items),
            "brand_new": new_items,
            "can_add_reg_no": len(upgrade_reg),
            "can_add_down_time": len(upgrade_down),
            "can_expand_stops": len(upgrade_stops),
            "already_matched_complete": len(already_full),
        }

    mt_audit = classify_stop_buses(mt_list)
    bd_audit = classify_stop_buses(bd_list)

    # Purulia blogs freshness split (2022-2023 vs 2017-2019) and bus-name overlap
    ex_names = {skel_name(b.get("bus_name")) for b in existing if b.get("bus_name")}
    p_recent = [r for r in purulia_rows if any(y in r["source_url"] for y in ("2022", "2023", "2024", "2025", "2026"))]
    p_old = [r for r in purulia_rows if r not in p_recent]
    p_new_names = sum(1 for r in purulia_rows if skel_name(r["bus_name"]) not in ex_names)

    out = {
        "mytownservice_combined": {
            "total_clean": mt_audit["total_parsed"],
            "brand_new_count": len(mt_audit["brand_new"]),
            "can_add_reg_no": mt_audit["can_add_reg_no"],
            "can_add_down_time": mt_audit["can_add_down_time"],
            "can_expand_stops": mt_audit["can_expand_stops"],
            "already_complete": mt_audit["already_matched_complete"],
            "brand_new": mt_audit["brand_new"],
        },
        "purba_bardhaman_official_pdfs": {
            "total_clean": bd_audit["total_parsed"],
            "brand_new_count": len(bd_audit["brand_new"]),
            "can_add_reg_no": bd_audit["can_add_reg_no"],
            "can_add_down_time": bd_audit["can_add_down_time"],
            "can_expand_stops": bd_audit["can_expand_stops"],
            "already_complete": bd_audit["already_matched_complete"],
            "brand_new": bd_audit["brand_new"],
        },
        "purulia_village_blogs": {
            "total_departures": len(purulia_rows),
            "recent_2022_2023": len(p_recent),
            "older_2017_2019": len(p_old),
            "distinct_new_bus_names_hits": p_new_names,
            "recent_rows": p_recent,
        },
        "purba_medinipur_depots": {
            "total_haldia_rows": len(med_rows),
            "rows": med_rows,
        },
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== DOC1 + DOC2 (Part 5/6) MYTOWNSERVICE AUDIT ===")
    for k in ("total_clean", "brand_new_count", "can_add_reg_no", "can_add_down_time", "can_expand_stops", "already_complete"):
        print(f"  {k}: {out['mytownservice_combined'][k]}")
    print("=== DOC3 PURBA BARDHAMAN OFFICIAL PDFs (2023-2026) AUDIT ===")
    for k in ("total_clean", "brand_new_count", "can_add_reg_no", "can_add_down_time", "can_expand_stops", "already_complete"):
        print(f"  {k}: {out['purba_bardhaman_official_pdfs'][k]}")
    print("=== DOC2 PART 1 (PURULIA BLOGS) & PART 2 (PURBA MEDINIPUR HALDIA) ===")
    print(f"  Purulia departures parsed: {len(purulia_rows)} (2022-23: {len(p_recent)}, 2017-19: {len(p_old)}, unseen bus names rows: {p_new_names})")
    print(f"  Purba Medinipur Haldia depot UP+Return rows: {len(med_rows)}")
    print("Saved clean extraction ->", OUT_PATH)


if __name__ == "__main__":
    main()
