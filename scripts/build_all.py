#!/usr/bin/env python3
"""Authoritative full build + verification pipeline for BusJatri.

Locks exact script execution order so no generator overwrites another's
styles, bundles, railway stations, lang.js, headers/footers, or sitemaps.
Ends by running scripts/verify_release.py.

Usage:
  python3 scripts/build_all.py           # full rebuild + all release gates
  python3 scripts/build_all.py --quick   # rebuild data/JS/CSS bundles only + quick verify
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], extra_env: dict[str, str] | None = None) -> None:
    env = os.environ.copy()
    env.setdefault("SITE_BASE", "https://busjatri.in")
    if extra_env:
        env.update(extra_env)
    print(f"\n>>> {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Run full BusJatri build and verification pipeline.")
    ap.add_argument("--quick", action="store_true", help="Rebuild CSS/JS bundles, railway data, client index, and run quick gate only.")
    args = ap.parse_args()

    py = sys.executable
    run([py, "design/build.py"])
    run([py, "app/build.py"])
    run([py, "scripts/build_bundles.py"])
    run([py, "scripts/add_railway_stations.py"], extra_env={"SKIP_GEOCODE": "1"})
    run([py, "scripts/build_client_data.py"])

    if args.quick:
        run([py, "scripts/verify_release.py", "--skip-seo"])
        return

    run([py, "scripts/gen_seo_pages.py"])
    run([py, "scripts/build_city_route_pages.py"])
    run([py, "scripts/gen_reverse_routes.py", "--write"])
    run([py, "scripts/gen_stand_v2.py", "--all"])
    run([py, "scripts/gen_stop_network.py", "--write"])
    run([py, "scripts/gen_guides.py"])
    run([py, "scripts/finalize_pages.py"])
    run([py, "scripts/verify_release.py"])


if __name__ == "__main__":
    main()
