#!/usr/bin/env python3
"""Remove scraped label junk and fix confirmed spelling typos in data/busjatri_data.json.
Idempotent.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "busjatri_data.json"

JUNK_EXACT = frozenset((
    "p", "t", "234", "jn", "nr", "nh", "ne", "sr",
    "contact no :", "contact no:", "registration no:", "main route:",
    "bus type:", "bus agency name:",
))

TYPO_MAP = {
    "Bardhaman Station Mor": "Bardhaman Station More",
    "Bardhhaman": "Bardhaman",
    "Bardhhaman Bypass": "Bardhaman Bypass",
    "Bardhhaman Station": "Bardhaman Station",
    "Barrabazar": "Barabazar",
    "Bkrampur": "Bikrampur",
    "Durgapur CIty Center": "Durgapur City Center",
    "Nababahat Bus Stand(Bardhaman)": "Nababhat Bus Stand(Bardhaman)",
}


def clean_place_str(val):
    s = " ".join(str(val or "").split()).strip()
    if not s:
        return ""
    if s.lower() in JUNK_EXACT:
        return None
    if s.endswith(":") and len(s) <= 28:
        return None
    s = re.sub(r"^Via\s*:\s*", "", s, flags=re.I).strip()
    return TYPO_MAP.get(s, s)


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buses = data.get("buses", [])
    removed_stops = 0
    fixed_names = 0

    for b in buses:
        for fld in ("origin", "destination"):
            orig_v = b.get(fld) or ""
            nv = clean_place_str(orig_v)
            if nv and nv != orig_v:
                b[fld] = nv
                fixed_names += 1

        sts = b.get("stoppages") or []
        if sts:
            new_sts = []
            changed = False
            for st in sts:
                raw_n = st.get("name") or ""
                cn = clean_place_str(raw_n)
                if cn is None or cn == "":
                    removed_stops += 1
                    changed = True
                    continue
                if cn != raw_n:
                    st["name"] = cn
                    fixed_names += 1
                    changed = True
                new_sts.append(st)
            if changed:
                b["stoppages"] = new_sts
                b["total_stoppages"] = len(new_sts)

    stops_dict = data.get("stops")
    stops_cleaned = 0
    if isinstance(stops_dict, dict):
        for bad_k in list(stops_dict.keys()):
            if clean_place_str(bad_k) is None:
                stops_dict.pop(bad_k, None)
                stops_cleaned += 1

    if removed_stops or fixed_names or stops_cleaned:
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"clean_stop_typos: removed={removed_stops} fixed={fixed_names} stops_dict_removed={stops_cleaned}")


if __name__ == "__main__":
    main()
