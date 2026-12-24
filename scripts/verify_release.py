#!/usr/bin/env python3
"""Pre-deploy release verification gate for BusJatri.

Runs all local correctness, data-integrity, duplicate-title SEO, and search tests
before any push/deploy reaches production.
"""
import argparse
import glob
import json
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
    # Check app/*.js vs js/*.js sync
    for src in sorted((ROOT / "app").rglob("*.js")):
        dst = ROOT / "js" / src.name
        if not dst.exists() or src.read_bytes() != dst.read_bytes():
            raise SystemExit(f"Stale js/{src.name}: run python3 app/build.py")
    print(f"OK - data & bundles synced ({len(buses)} buses)")


def check_seo_pages_if_present():
    routes = glob.glob(str(ROOT / "bus-time-table" / "*.html"))
    if not routes:
        print("SKIP - no bus-time-table/*.html present")
        return
    dup_script = ROOT / "scripts" / "check_duplicate_titles.py"
    if dup_script.exists():
        subprocess.run([sys.executable, str(dup_script)], cwd=ROOT, check=True)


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
