#!/usr/bin/env python3
"""Step 1 data cleanup:
1. Remove 8 verified non-city duplicate/untimed-stub buses and log in data/removed_duplicates.json.
2. Fix 45 Nababhat <-> Kalna records where departure time leaked into destination/operator/bus_name,
   and add 301 redirects in _redirects for the retired bogus time-suffixed route URLs.
3. Normalize dirty/long non-city operator names and Unicode reg_no artifacts without touching city/mini buses.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"
DUP_LOG_PATH = ROOT / "data" / "removed_duplicates.json"
REDIR_PATH = ROOT / "_redirects"

REMOVE_IDS = {
    "debibala-travels-barakar-arambagh": "duplicate 5:30 AM Barakar-Arambagh service matching aniket-barakar-arambagh-28 (operator DEBIBALA TRAVELS, identical 15-stop schedule)",
    "kalna-to-nababhat-2-00pm": "duplicate 2:00 PM Kalna-Nababhat service matching ramkrishna-wb435284-second-trip-kalna-to-nababhat",
    "sbstc-garhbhowanipur-kolkata-0": "duplicate 8:15 AM SBSTC Garhbhowanipur-Kolkata service matching sbstc-garh-bhowanipur-kolkata",
    "sbstc-digha-to-kalna": "untimed 0-stop SBSTC Digha-Kalna stub superseded by 3 timed SBSTC Digha-Kalna services",
    "sbstc-suri-to-digha": "untimed SBSTC Suri-Digha copy superseded by 3 timed SBSTC Suri-Digha services",
    "abhishek-benachity-to-nabadwip-4949": "untimed kolkata-travel-router copy (reg 4949) matching timed 6:00 AM abhishek-benachity-nabadwip-11 (WB41G9349)",
    "abhishek-benachity-to-nabadwip-4949-1": "untimed return copy matching timed 12:20 PM abhishek-wb41g9349-benachity-nabadwip-1206-dn (WB41G9349)",
    "biswas-illambazar-to-nabadwip-2201": "untimed copy matching timed 4:30 AM 29-stop biswas-travels-illambazar-nabadwip-4975",
}

DIRTY_OP_FIXES = {
    "sbstc-purulia-kolkata-704": ("SBSTC", None),
    "sbstc-medinipur-asansol-1481": ("SBSTC", None),
    "sbstc-manbazar-durgapur-city-center": ("SBSTC", None),
    "joyveer-travel-with-smile-x-x-5880": ("JOYVEER জয়বীর (TRAVEL WITH SMILE)", None),
    "shreedhar-chandrakona-road-howrah-4339": ("Private", None),
    "aayan-bankura-ramchandrapur": ("Private", None),
    "manasi-bankura-bus-stand-bangla": ("Private", None),
    "maa-nachinda-super-fast-durgachak-bankura": ("Private", None),
    "shreedhar-ramjibanpur-central-bus-stand-howrah": ("Private", None),
    "shubhasree-travels-ma-parbati-bankura-kashipur": ("SHUBHASREE TRAVELS", None),
    "shubhasree-travels-ma-parbati-kashipur-bankura": ("SHUBHASREE TRAVELS", None),
    "wbbin-tatanagar-to-dharmatala": ("SHANKAR PARWATI", "SHANKAR PARWATI"),
    "wbbin-barabazar-to-durgapur-station": ("Private", None),
    "wbbin-durgapur-to-dishergarh": ("Private", None),
    "mangrol-digha-service-mangrol-digha": ("Private", None),
    "jangipur-asansol-bus-jangipur-asansol": ("Private", None),
    "phulkusma-mecheda-bus-fulkusma-mecheda": ("Private", None),
    "esplanade-howrah-station-bus-esplanade-howrah-station": ("Private", None),
    "bishnupur-old-digha-bus-bishnupur-old-digha": ("Private", None),
    "bishnupur-taldangra-bus-bishnupur-taldangra": ("Private", None),
    "midnapore-central-bus-stand-midnapore-central-durgachak-central": ("Private", None),
    "hetiya-kotulpur-burdwan-hetiya-alisha": ("Private", None),
}


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    buses = data["buses"]

    existing_dups = []
    if DUP_LOG_PATH.exists():
        existing_dups = json.loads(DUP_LOG_PATH.read_text(encoding="utf-8"))
    seen_dup_ids = {x.get("id") for x in existing_dups}

    kept_buses = []
    removed_cnt = 0
    nk_fixed = 0
    op_fixed = 0
    reg_fixed = 0

    for b in buses:
        bid = b.get("id", "")
        if bid in REMOVE_IDS:
            removed_cnt += 1
            if bid not in seen_dup_ids:
                existing_dups.append({
                    "id": bid,
                    "bus_name": b.get("bus_name", ""),
                    "route": f"{b.get('origin', '')} - {b.get('destination', '')}",
                    "time": b.get("departure_time", ""),
                    "source": b.get("source", ""),
                    "reason": REMOVE_IDS[bid],
                })
                seen_dup_ids.add(bid)
            continue

        # Fix Nababhat <-> Kalna time-corrupted destinations / operators
        orig = str(b.get("origin", "")).strip()
        dest = str(b.get("destination", "")).strip()
        if re.search(r"^(?:Kalna|Nababhat)\s+\d{1,2}\s+\d{2}\s*(?:am|pm)$", dest, re.I):
            clean_dest = "Kalna" if dest.lower().startswith("kalna") else "Nababhat"
            b["destination"] = clean_dest
            b["route"] = f"{orig} - {clean_dest}"
            b["operator"] = "Private"
            b["bus_name"] = f"{orig}–{clean_dest} Express"
            nk_fixed += 1

        # Fix dirty/long non-city operators
        if bid in DIRTY_OP_FIXES:
            new_op, new_name = DIRTY_OP_FIXES[bid]
            b["operator"] = new_op
            if new_name:
                b["bus_name"] = new_name
            if bid == "wbbin-tatanagar-to-dharmatala":
                b["reg_no"] = ""
            op_fixed += 1
        elif str(b.get("operator", "")).strip() == "South Bengal State Transport Corporation":
            b["operator"] = "SBSTC"
            op_fixed += 1

        if str(b.get("reg_no", "")).strip() == "—":
            b["reg_no"] = ""
            reg_fixed += 1

        kept_buses.append(b)

    data["buses"] = kept_buses
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    DUP_LOG_PATH.write_text(json.dumps(existing_dups, ensure_ascii=False, indent=1), encoding="utf-8")

    # Add 301 redirects for any Kalna/Nababhat time-suffixed HTML files before gen_seo_pages deletes them
    btt_dir = ROOT / "bus-time-table"
    existing_redirs = REDIR_PATH.read_text(encoding="utf-8") if REDIR_PATH.exists() else ""
    existing_srcs = {ln.split()[0] for ln in existing_redirs.splitlines() if ln.strip() and not ln.strip().startswith("#")}
    add_lines = []
    for p in sorted(btt_dir.glob("*-to-*.html")):
        stem = p.stem
        if re.match(r"^nababhat-to-kalna-\d+-\d+(?:am|pm)$", stem):
            src = f"/bus-time-table/{stem}"
            if src not in existing_srcs:
                add_lines.append(f"{src} /bus-time-table/nababhat-to-kalna 301")
                existing_srcs.add(src)
        elif re.match(r"^kalna-to-nababhat-\d+-\d+(?:am|pm)$", stem):
            src = f"/bus-time-table/{stem}"
            if src not in existing_srcs:
                add_lines.append(f"{src} /bus-time-table/kalna-to-nababhat 301")
                existing_srcs.add(src)

    if add_lines:
        new_txt = existing_redirs.rstrip("\n") + "\n" + "\n".join(add_lines) + "\n"
        REDIR_PATH.write_text(new_txt, encoding="utf-8")

    print(
        f"cleanup_step1: removed={removed_cnt}, nk_fixed={nk_fixed}, op_fixed={op_fixed}, "
        f"reg_fixed={reg_fixed}, redirs_added={len(add_lines)}, total_buses={len(kept_buses)}"
    )


if __name__ == "__main__":
    main()
