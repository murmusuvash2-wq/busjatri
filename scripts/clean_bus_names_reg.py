#!/usr/bin/env python3
"""Separate embedded vehicle registration numbers (e.g. 'Neha-WB536392') from bus_name/operator
into reg_no inside data/busjatri_data.json. Idempotent.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "busjatri_data.json"

REG_RE = re.compile(r"\b((?:WB|JH|OD|OR|BR|AS)[-\s]?\d{1,2}[-\s]?[A-Z]{0,3}[-\s]?\d{3,4})\b", re.I)
HAS_REG_RE = re.compile(r"(WB|JH|OD|OR|BR|AS)[-\s]?\d{2}", re.I)
TRAIL_4_TO_RE = re.compile(r"^(.+\bto\b.+?)[-\s]+(\d{4})$", re.I)
TRAIL_4_DASH_RE = re.compile(r"^([A-Za-z][A-Za-z\s.&]+?)[-/](\d{4})$")
ROUTE_TO_NAME_RE = re.compile(r"^(.+?)\s+to\s+(.+)$", re.I)


def strip_route_suffix(bn, origin="", destination=""):
    """Turn '<Bus Name> <Origin> To/- <Dest>' into '<Bus Name>' (preserving SBSTC/WBTC route names)."""
    s = str(bn or "").strip()
    ow1 = re.split(r"[\s,(]+", str(origin or "").strip())[0].lower()
    dw1 = re.split(r"[\s,(]+", str(destination or "").strip())[0].lower()
    if len(ow1) < 3 or len(dw1) < 3:
        return s
    m = ROUTE_TO_NAME_RE.match(s)
    if m:
        left = m.group(1).strip()
        idx = left.lower().find(ow1)
        if idx > 0:
            bus_part = left[:idx].strip(" -–—")
            if bus_part.lower() in ("sbstc", "nbstc", "wbtc", "cstc"):
                route_tail = re.sub(r"\s+to\s+", "-", s[idx:].strip(), flags=re.I)
                return f"{bus_part.upper()} {route_tail}".strip()
            if len(bus_part) >= 3 and bus_part.lower() not in ("new", "old", "via", "bus"):
                return bus_part
    # Also strip inline '<Origin>-<Dest>' when followed by optional '(AC Sleeper)' etc.
    hyph = re.search(rf"\s+{re.escape(ow1)}\w*\s*[-–—]\s*{re.escape(dw1)}\w*(?=\s*(?:\(|$))", s, flags=re.I)
    if hyph and hyph.start() > 0:
        bus_part = (s[:hyph.start()] + s[hyph.end():]).strip()
        bus_part = re.sub(r"\s+", " ", bus_part).strip(" -–—")
        if len(bus_part) >= 3 and not any(k in bus_part.lower() for k in ("sbstc", "nbstc", "wbtc", "cstc")):
            return bus_part
    return s


def clean_bus_name_and_reg(bn, cur_reg=""):
    s = str(bn or "").replace("\xa0", " ").strip()
    if not s:
        return s, str(cur_reg or "").strip()

    regs = []
    for m in REG_RE.finditer(s):
        r = re.sub(r"[-\s]+", "", m.group(1)).upper()
        if r not in regs:
            regs.append(r)

    parts = re.split(r"\s+\bor\b\s+", s, flags=re.I)
    cleaned_parts = []
    for p in parts:
        p2 = REG_RE.sub(" ", p)
        p2 = re.sub(r"[-\s]+\d{5,6}\b", " ", p2)
        p2 = re.sub(r"^[\s\-–—/&,]+|[\s\-–—/&,]+$", "", p2)
        p2 = re.sub(r"\s*[-–—]\s*$", "", p2)
        p2 = re.sub(r"\s*[-–—]\s*(First|Second|Third)\s+Trip\b", r" (\1 Trip)", p2, flags=re.I)
        p2 = re.sub(r"\s*[-–—]\s+", " ", p2)
        p2 = re.sub(r"\s+", " ", p2).strip()
        if p2 and p2.lower() not in [c.lower() for c in cleaned_parts]:
            cleaned_parts.append(p2)

    clean_name = " / ".join(cleaned_parts) if cleaned_parts else s
    m4 = TRAIL_4_TO_RE.match(clean_name) or TRAIL_4_DASH_RE.match(clean_name)
    if m4:
        clean_name = m4.group(1).strip()
        regs.append(m4.group(2))

    final_reg = str(cur_reg or "").strip()
    if (not final_reg or final_reg == "—") and regs:
        final_reg = regs[0]
    return clean_name, final_reg


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    updated = 0
    for b in data.get("buses", []):
        bn = b.get("bus_name") or ""
        op = b.get("operator") or ""
        reg = b.get("reg_no") or ""
        dirty = False
        new_bn, new_reg = bn, reg
        if HAS_REG_RE.search(new_bn) or TRAIL_4_TO_RE.match(new_bn.strip()) or TRAIL_4_DASH_RE.match(new_bn.strip()):
            new_bn, new_reg = clean_bus_name_and_reg(new_bn, new_reg)
        stripped = strip_route_suffix(new_bn, b.get("origin") or "", b.get("destination") or "")
        if stripped != new_bn:
            new_bn = stripped
        if new_bn != bn or new_reg != reg:
            b["bus_name"] = new_bn
            b["reg_no"] = new_reg
            dirty = True
        if HAS_REG_RE.search(op):
            cop, _ = clean_bus_name_and_reg(op, "")
            if cop != op:
                b["operator"] = cop
                dirty = True
        if dirty:
            updated += 1

    if updated and not args.dry_run:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"clean_bus_names_reg: {updated} bus record(s) cleaned{' (dry-run)' if args.dry_run else ''}")


if __name__ == "__main__":
    main()
