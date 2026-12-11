#!/usr/bin/env python3
"""Permanently replace external scraper/site prefixes in bus IDs with clean BusJatri slugs.

Strips third-party site tags (bussathi-, wbbus-in-, wbbus-ext-, wbbus-,
wbbustime-, wbbustimecom-, wimb-, kbop-, ktr-, gtfs-, ct-) from bus.id across
data/busjatri_data.json (buses, routes, stops) and data/time-overrides.json,
while storing an old_id -> new_id lookup in data/id-aliases.json for any legacy
bookmarks/WhatsApp shares and user localStorage keys.

Idempotent: safe to re-run repeatedly (chains existing aliases cleanly).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
OVERRIDES_PATH = ROOT / "data" / "time-overrides.json"
ALIASES_PATH = ROOT / "data" / "id-aliases.json"

EXT_PREFIXES = (
    "wbbustimecom-",
    "wbbustime-",
    "wbbus-in-",
    "wbbus-ext-",
    "wbbus-",
    "bussathi-",
    "wimb-",
    "kbop-",
    "ktr-government-",
    "ktr-private-",
    "ktr-",
    "gtfs-kol-wbtc-",
    "gtfs-kol-pvt-",
    "gtfs-wbtc-",
    "gtfs-",
    "ct-",
)

EXT_SUBSTR_CHECK = (
    "bussathi",
    "wbbus",
    "wbbustime",
    "wimb",
    "kbop",
    "kolbusopedia",
    "whereismybus",
)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def short_place(s):
    base = re.sub(r"\([^)]*\)", "", str(s or "")).strip()
    return slug(base) or slug(s)


def build_clean_id(b, old_id, used):
    tail = old_id
    matched_pref = ""
    for pref in EXT_PREFIXES:
        if tail.startswith(pref):
            matched_pref = pref
            tail = tail[len(pref):]
            break
    if not matched_pref:
        return old_id

    o_sl = short_place(b.get("origin", ""))
    d_sl = short_place(b.get("destination", ""))
    name_sl = slug(b.get("bus_name", ""))
    op_sl = slug(b.get("operator", ""))

    # Guard against bare/generic stripped tails like "sbstc-872", "private-8", "c8", "1481"
    m_num = re.search(r"-(\d+)$", tail)
    num_suffix = ("-" + m_num.group(1)) if m_num else ""
    bare_tail = re.sub(r"-\d+$", "", tail)
    needs_route = (
        not tail
        or len(tail) < 5
        or bare_tail in ("private", "government", "sbstc", "wbtc", "nbstc", "bus", "cstc", "")
        or bool(re.fullmatch(r"[a-z]{0,3}\d{1,5}[a-z]?", bare_tail))
        or (o_sl and o_sl not in tail and d_sl and d_sl not in tail and len(bare_tail) < 12)
    )

    if needs_route and o_sl and d_sl:
        head = name_sl if (name_sl and name_sl != "-") else (op_sl or "bus")
        if head in ("wbtc-ctc", "wbtc-govt"):
            head = "wbtc"
        elif "south-bengal" in head:
            head = "sbstc"
        cand_parts = [p for p in (head, o_sl, d_sl) if p]
        cand = "-".join(cand_parts)
        if num_suffix and not cand.endswith(num_suffix):
            cand += num_suffix
    else:
        cand = tail

    # Ensure no lingering external substring remains
    for bad in EXT_SUBSTR_CHECK:
        cand = cand.replace(bad + "-", "").replace("-" + bad, "").strip("-")
    if not cand:
        cand = slug(f"{name_sl or 'bus'}-{o_sl}-{d_sl}") or "bus"

    # Trim extreme length while keeping uniqueness
    if len(cand) > 72:
        cand = cand[:72].strip("-")

    final = cand
    n = 2
    while final in used:
        final = f"{cand}-{n}"
        n += 1
    return final


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data["buses"]

    aliases = {}
    if ALIASES_PATH.exists():
        try:
            aliases = json.loads(ALIASES_PATH.read_text(encoding="utf-8"))
        except Exception:
            aliases = {}

    used = set()
    # Reserve already-clean IDs first
    for b in buses:
        bid = str(b.get("id") or "")
        if not any(bid.startswith(p) for p in EXT_PREFIXES):
            used.add(bid)

    id_map = {}
    for b in buses:
        old_id = str(b.get("id") or "")
        if not any(old_id.startswith(p) for p in EXT_PREFIXES):
            continue
        new_id = build_clean_id(b, old_id, used)
        used.add(new_id)
        b["id"] = new_id
        id_map[old_id] = new_id

    # Update chained aliases (legacy -> intermediate -> final)
    for k, v in list(aliases.items()):
        if v in id_map:
            aliases[k] = id_map[v]
    aliases.update(id_map)

    # Update routes/stops ID refs if present inside busjatri_data.json
    for r in (data.get("routes") or {}).values():
        if isinstance(r, dict) and isinstance(r.get("bus_ids"), list):
            r["bus_ids"] = [id_map.get(i, i) for i in r["bus_ids"]]
    for s in (data.get("stops") or {}).values():
        if isinstance(s, dict) and isinstance(s.get("bus_ids"), list):
            s["bus_ids"] = [id_map.get(i, i) for i in s["bus_ids"]]

    if id_map:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Update data/time-overrides.json keys cleanly
    ov_updated = 0
    if OVERRIDES_PATH.exists():
        ov = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
        new_ov = {}
        changed_ov = False
        for k, v in ov.items():
            nk = id_map.get(k, aliases.get(k, k))
            if nk != k:
                changed_ov = True
                ov_updated += 1
            new_ov[nk] = v
        if changed_ov:
            OVERRIDES_PATH.write_text(json.dumps(new_ov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ALIASES_PATH.write_text(json.dumps(aliases, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Renamed {len(id_map)} bus IDs; updated {ov_updated} time-overrides; total aliases={len(aliases)}")


if __name__ == "__main__":
    main()
