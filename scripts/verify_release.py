#!/usr/bin/env python3
"""Pre-deploy release verification gate for BusJatri.

Runs all local correctness, data-integrity, railway-attachment, search,
redirect/render, duplicate-title, and sitewide HTML health checks before push.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_data_and_bundles():
    raw = json.loads((ROOT / "data" / "busjatri_data.json").read_text(encoding="utf-8"))
    buses = raw.get("buses", [])
    app_idx = json.loads((ROOT / "data" / "app-index.json").read_text(encoding="utf-8"))
    if len(app_idx.get("buses", [])) != len(buses):
        raise SystemExit(
            f"Stale data/app-index.json: has {len(app_idx.get('buses', []))} buses vs {len(buses)} in busjatri_data.json. Run scripts/build_client_data.py"
        )
    raw_rail = sum(1 for v in (raw.get("stops") or {}).values() if isinstance(v, dict) and v.get("nearest_station"))
    idx_rail = sum(1 for v in (app_idx.get("stops") or {}).values() if isinstance(v, dict) and v.get("nearest_station"))
    if raw_rail < 1000 or idx_rail < 1000:
        raise SystemExit(
            f"Railway data missing! busjatri_data.json nearest_station={raw_rail}, app-index.json={idx_rail} (expected >=1000). Run SKIP_GEOCODE=1 python3 scripts/add_railway_stations.py && python3 scripts/build_client_data.py"
        )
    # Check app/*.js vs js/*.js sync
    for src in sorted((ROOT / "app").rglob("*.js")):
        dst = ROOT / "js" / src.name
        if not dst.exists() or src.read_bytes() != dst.read_bytes():
            raise SystemExit(f"Stale js/{src.name}: run python3 app/build.py")
    print(f"OK - data & bundles synced ({len(buses)} buses, nearest_station={idx_rail})")


def check_html_health():
    files = (
        list(ROOT.glob("*.html"))
        + list((ROOT / "bus-time-table").glob("*.html"))
        + list((ROOT / "via").glob("*.html"))
        + list((ROOT / "guides").glob("*.html"))
    )
    missing_vp = []
    missing_theme = []
    missing_lang = []
    dup_faq = []
    guide_no_faq = []

    for f in files:
        if f.parent == ROOT and f.name in ("admin.html", "404.html"):
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        head = txt.split("</head>", 1)[0]
        if "viewport" not in head:
            missing_vp.append(f.name)
        if "bj-theme" not in head and "seo-theme" not in head:
            missing_theme.append(f.name)
        if "lang.js" not in txt and "app.bundle.js" not in txt:
            missing_lang.append(f"{f.parent.name}/{f.name}")
        if f.parent.name == "bus-time-table" and not f.name.startswith("demo-"):
            if txt.count("Frequently Asked Questions") >= 2:
                dup_faq.append(f.name)
            if "Bus Route Guide" in txt and 'class="bj-faq"' not in txt:
                guide_no_faq.append(f.name)

    errors = []
    if missing_vp:
        errors.append(f"missing viewport ({len(missing_vp)}): {missing_vp[:3]}")
    if missing_theme:
        errors.append(f"missing head dark-theme ({len(missing_theme)}): {missing_theme[:3]}")
    if missing_lang:
        errors.append(f"missing lang.js/app.bundle.js ({len(missing_lang)}): {missing_lang[:3]}")
    if dup_faq:
        errors.append(f"duplicate FAQ heading ({len(dup_faq)}): {dup_faq[:3]}")
    if guide_no_faq:
        errors.append(f"route guide missing .bj-faq ({len(guide_no_faq)}): {guide_no_faq[:3]}")
    if errors:
        raise SystemExit("HTML HEALTH FAILED: " + " | ".join(errors))
    print(f"OK - HTML health clean ({len(files)} pages: vp=0, theme=0, lang=0, faq=0 errors)")


def check_seo_pages_if_present():
    routes = glob.glob(str(ROOT / "bus-time-table" / "*.html"))
    if not routes:
        print("SKIP - no bus-time-table/*.html present")
        return
    dup_script = ROOT / "scripts" / "check_duplicate_titles.py"
    if dup_script.exists():
        subprocess.run([sys.executable, str(dup_script)], cwd=ROOT, check=True)
    redir_script = ROOT / "scripts" / "test_worker_redirects.js"
    if redir_script.exists():
        subprocess.run(["node", str(redir_script)], cwd=ROOT, check=True)
    render_script = ROOT / "scripts" / "render_test.js"
    if render_script.exists():
        subprocess.run(["node", str(render_script)], cwd=ROOT, check=True)
    check_html_health()


def run_node_tests():
    subprocess.run(["node", "scripts/test_search_flow.js"], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-seo", action="store_true")
    args = ap.parse_args()
    check_data_and_bundles()
    run_node_tests()
    if not args.skip_seo:
        check_seo_pages_if_present()
    print("ALL RELEASE GATES PASSED.")


if __name__ == "__main__":
    main()
