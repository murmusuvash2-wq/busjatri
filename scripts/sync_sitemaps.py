#!/usr/bin/env python3
"""Synchronize all BusJatri XML sitemaps and sitemap-index.xml as a single source of truth.

Rules enforced idempotently:
  1. Never include 301/302 URLs from `_redirects`.
  2. Never include `noindex` or non-self-canonical HTML pages.
  3. Include every genuine indexable public page across:
       - `sitemap-city.xml` (Kolkata city routes)
       - `sitemap-popular.xml` (popular featured corridors)
       - `sitemap-extra.xml` (static pages + `/guides/` + `/guides/<slug>`)
       - `sitemap-via.xml` (`via/<stop>` hubs)
       - `sitemap.xml` (`/`, `/bus-time-table/`, all indexable routes, operators & `buses-from-*` stand hubs not already in city/popular)
  4. Stamp today's `<lastmod>` on all 5 child sitemaps in `sitemap-index.xml`.
"""

import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://busjatri.in"
TODAY = date.today().isoformat()

LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
CANON_RE = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', re.I)


def load_redirects():
    out = set()
    rf = ROOT / "_redirects"
    if not rf.exists():
        return out
    for line in rf.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) >= 3 and parts[2] in ("301", "302"):
            src = parts[0].strip()
            rel = src.lstrip("/")
            if rel.endswith(".html"):
                rel = rel[:-5]
            out.add(f"{BASE}/{rel}".rstrip("/"))
    return out


def url_to_path(url: str) -> Path | None:
    if not url.startswith(BASE):
        return None
    rel = url[len(BASE):].lstrip("/")
    if not rel:
        return ROOT / "index.html"
    if rel.endswith(".pdf"):
        return ROOT / rel
    if rel.endswith("/"):
        return ROOT / rel / "index.html"
    return ROOT / f"{rel}.html"


def is_indexable_html(path: Path, expected_url: str, redirects: set[str]) -> bool:
    if not path.exists() or path.suffix != ".html":
        return False
    if expected_url.rstrip("/") in redirects:
        return False
    head = path.read_text(encoding="utf-8", errors="ignore")[:4000]
    if "noindex" in head.lower():
        return False
    m = CANON_RE.search(head)
    if m:
        can = m.group(1).rstrip("/")
        if can != expected_url.rstrip("/"):
            return False
    return True


def clean_existing_sitemap(sm_path: Path, redirects: set[str]) -> list[tuple[str, str]]:
    """Return surviving (url, url_xml_block) keeping valid, non-redirected, indexable URLs."""
    if not sm_path.exists():
        return []
    txt = sm_path.read_text(encoding="utf-8")
    out = []
    seen = set()
    for m in re.finditer(r"<url>\s*<loc>([^<]+)</loc>.*?</url>", txt, re.S):
        u = m.group(1).strip()
        norm = u.rstrip("/") if not u.endswith(("guides/", "bus-time-table/", f"{BASE}/")) else u
        if norm in seen:
            continue
        if u.rstrip("/") in redirects:
            continue
        fp = url_to_path(u)
        if fp is None:
            continue
        if fp.suffix == ".pdf":
            if not fp.exists():
                continue
        elif not is_indexable_html(fp, u, redirects):
            continue
        seen.add(norm)
        out.append((u, m.group(0)))
    return out


def write_urlset(path: Path, blocks: list[str]):
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(blocks)
        + "\n</urlset>\n"
    )
    path.write_text(content, encoding="utf-8")


def main():
    redirects = load_redirects()

    # 1. Clean existing specialized sitemaps first (city, popular, extra)
    city_items = clean_existing_sitemap(ROOT / "sitemap-city.xml", redirects)
    pop_items = clean_existing_sitemap(ROOT / "sitemap-popular.xml", redirects)
    extra_items = clean_existing_sitemap(ROOT / "sitemap-extra.xml", redirects)

    write_urlset(ROOT / "sitemap-city.xml", [b for _, b in city_items])
    write_urlset(ROOT / "sitemap-popular.xml", [b for _, b in pop_items])

    extra_urls = {u.rstrip("/") for u, _ in extra_items}
    extra_blocks = [b for _, b in extra_items]
    # Ensure /guides/ and every guide html are in sitemap-extra.xml
    guide_paths = [ROOT / "guides" / "index.html"] + sorted(
        p for p in (ROOT / "guides").glob("*.html") if p.name != "index.html"
    )
    for gp in guide_paths:
        if not gp.exists():
            continue
        u = f"{BASE}/guides/" if gp.name == "index.html" else f"{BASE}/guides/{gp.stem}"
        if u.rstrip("/") not in extra_urls and is_indexable_html(gp, u, redirects):
            extra_urls.add(u.rstrip("/"))
            extra_blocks.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>")
    if (ROOT / "updates.html").exists():
        u = f"{BASE}/updates"
        if u.rstrip("/") not in extra_urls and is_indexable_html(ROOT / "updates.html", u, redirects):
            extra_urls.add(u.rstrip("/"))
            extra_blocks.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>")
    write_urlset(ROOT / "sitemap-extra.xml", extra_blocks)

    covered = (
        {u.rstrip("/") for u, _ in city_items}
        | {u.rstrip("/") for u, _ in pop_items}
        | extra_urls
    )

    # 2. Sync sitemap-via.xml with ALL indexable via/*.html pages
    via_items = clean_existing_sitemap(ROOT / "sitemap-via.xml", redirects)
    via_seen = {u.rstrip("/") for u, _ in via_items}
    via_blocks = [b for _, b in via_items]
    added_via = 0
    for vp in sorted((ROOT / "via").glob("*.html")):
        if vp.name == "index.html":
            continue
        u = f"{BASE}/via/{vp.stem}"
        if u.rstrip("/") not in via_seen and is_indexable_html(vp, u, redirects):
            via_seen.add(u.rstrip("/"))
            via_blocks.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.7</priority></url>")
            added_via += 1
    # Also ensure /via/ hub itself is included
    via_idx = ROOT / "via" / "index.html"
    if via_idx.exists():
        u = f"{BASE}/via/"
        if u.rstrip("/") not in via_seen and is_indexable_html(via_idx, u, redirects):
            via_seen.add(u.rstrip("/"))
            via_blocks.insert(0, f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>")
    write_urlset(ROOT / "sitemap-via.xml", via_blocks)

    # 3. Sync sitemap.xml with /, /bus-time-table/, and ALL indexable bus-time-table/*.html not in city/popular/extra
    main_items = clean_existing_sitemap(ROOT / "sitemap.xml", redirects)
    main_seen = set()
    main_blocks = []
    for u, b in main_items:
        norm = u.rstrip("/")
        if norm in covered or norm in main_seen:
            continue
        main_seen.add(norm)
        main_blocks.append(b)

    root_u = f"{BASE}/"
    if root_u.rstrip("/") not in main_seen:
        main_seen.add(root_u.rstrip("/"))
        main_blocks.insert(0, f"<url><loc>{root_u}</loc><lastmod>{TODAY}</lastmod><priority>1.0</priority></url>")

    btt_idx_u = f"{BASE}/bus-time-table/"
    if btt_idx_u.rstrip("/") not in main_seen:
        main_seen.add(btt_idx_u.rstrip("/"))
        main_blocks.insert(1, f"<url><loc>{btt_idx_u}</loc><lastmod>{TODAY}</lastmod><priority>0.9</priority></url>")

    added_btt = 0
    for bp in sorted((ROOT / "bus-time-table").glob("*.html")):
        if bp.name == "index.html":
            continue
        u = f"{BASE}/bus-time-table/{bp.stem}"
        norm = u.rstrip("/")
        if norm in covered or norm in main_seen:
            continue
        if is_indexable_html(bp, u, redirects):
            main_seen.add(norm)
            prio = "0.8" if (bp.name.startswith("buses-from-") or bp.name.endswith("-buses.html")) else "0.7"
            main_blocks.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority></url>")
            added_btt += 1
    write_urlset(ROOT / "sitemap.xml", main_blocks)

    # 3b. Sync sitemap-buses.xml with verified /bus/*.html profiles
    bus_blocks = []
    if (ROOT / "bus").exists():
        for bp in sorted((ROOT / "bus").glob("*.html")):
            u = f"{BASE}/bus/{bp.stem}"
            if is_indexable_html(bp, u, redirects):
                bus_blocks.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.6</priority></url>")
        write_urlset(ROOT / "sitemap-buses.xml", bus_blocks)

    # 4. Update sitemap-index.xml lastmod dates
    sm_idx = ROOT / "sitemap-index.xml"
    children = ["sitemap.xml", "sitemap-city.xml", "sitemap-popular.xml", "sitemap-via.xml", "sitemap-buses.xml", "sitemap-extra.xml"]
    idx_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for name in children:
        if (ROOT / name).exists():
            idx_lines.append(f"  <sitemap><loc>{BASE}/{name}</loc><lastmod>{TODAY}</lastmod></sitemap>")
    idx_lines.append("</sitemapindex>\n")
    sm_idx.write_text("\n".join(idx_lines), encoding="utf-8")

    total = len(main_blocks) + len(city_items) + len(pop_items) + len(via_blocks) + len(bus_blocks) + len(extra_blocks)
    print(
        f"sync_sitemaps: main={len(main_blocks)} (+{added_btt}), city={len(city_items)}, "
        f"popular={len(pop_items)}, via={len(via_blocks)} (+{added_via}), buses={len(bus_blocks)}, extra={len(extra_blocks)} | total={total}"
    )


if __name__ == "__main__":
    main()
