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
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    updated = 0
    for b in data.get("buses", []):
        bn = b.get("bus_name") or ""
        op = b.get("operator") or ""
        reg = b.get("reg_no") or ""
        dirty = False
        if HAS_REG_RE.search(bn) or TRAIL_4_TO_RE.match(bn.strip()) or TRAIL_4_DASH_RE.match(bn.strip()):
            cn, nreg = clean_bus_name_and_reg(bn, reg)
            if cn != bn or nreg != reg:
                b["bus_name"] = cn
                b["reg_no"] = nreg
                dirty = True
        if HAS_REG_RE.search(op):
            cop, _ = clean_bus_name_and_reg(op, "")
            if cop != op:
                b["operator"] = cop
                dirty = True
        if dirty:
            updated += 1

    if updated:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"clean_bus_names_reg: {updated} bus record(s) cleaned")


if __name__ == "__main__":
    main()
