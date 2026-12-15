#!/usr/bin/env python3
"""Canonicalize redirected internal links and neutralize broken local anchors."""

import glob
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ANCHOR_RE = re.compile(
    r'(<a\b([^>]*?)\bhref=(["\'])([^"\']+)\3([^>]*)>)(.*?)(</a>)',
    re.I | re.S,
)


def load_redirects():
    """Load exact-path 301/302 mappings from _redirects and resolve chains."""
    raw = {}
    rfile = ROOT / "_redirects"
    if not rfile.exists():
        return raw
    for ln in rfile.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split()
        if len(parts) < 2:
            continue
        src = parts[0].split("#")[0].split("?")[0]
        dst = parts[1]
        if "*" in src or not src.startswith("/"):
            continue
        raw[src.rstrip("/") or "/"] = dst
    resolved = {}
    for src, dst in raw.items():
        cur = dst
        for _ in range(4):
            base = cur.split("#")[0].split("?")[0].rstrip("/") or "/"
            if base in raw and raw[base] != cur:
                cur = raw[base]
            else:
                break
        resolved[src] = cur
    return resolved


def exists_on_disk(abs_path):
    """Return True if an extensionless or directory route exists locally."""
    clean = abs_path.split("#")[0].split("?")[0]
    if clean in ("", "/"):
        return (ROOT / "index.html").exists()
    rel = clean.lstrip("/")
    if clean.endswith("/"):
        return (ROOT / rel / "index.html").exists()
    return (
        (ROOT / rel).is_file()
        or (ROOT / (rel + ".html")).is_file()
        or (ROOT / rel / "index.html").is_file()
    )


def format_href(page_rel, target_abs):
    """Format an absolute site path concisely relative to page_rel when in same folder."""
    if "#" in target_abs or "?" in target_abs:
        return target_abs
    if target_abs == "/":
        return "../" if "/" in page_rel else "/"
    page_dir = os.path.dirname(page_rel)
    tgt_rel = target_abs.lstrip("/")
    if page_dir and tgt_rel.startswith(page_dir + "/"):
        return tgt_rel[len(page_dir) + 1 :]
    if "/" in page_rel:
        return "../" + tgt_rel
    return tgt_rel


def fix_file(path, redirs):
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8", errors="ignore")
    stats = {"redir": 0, "removed": 0, "unwrapped": 0}

    def repl(m):
        open_tag, a1, q, href, a2, inner, close_tag = m.groups()
        if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "#")):
            return m.group(0)
        clean, *rest = href.split("#", 1)
        frag = ("#" + rest[0]) if rest else ""
        clean_q = clean.split("?", 1)[0]
        if not clean_q:
            return m.group(0)

        if clean_q.startswith("/"):
            abs_p = clean_q
        else:
            joined = os.path.normpath(os.path.join(os.path.dirname(rel), clean_q)).replace("\\", "/")
            abs_p = "/" if joined in (".", "") else ("/" + joined.lstrip("/"))
        key = abs_p.rstrip("/") or "/"

        if key in redirs:
            target = redirs[key]
            t_clean = target.split("#")[0].split("?")[0]
            if exists_on_disk(t_clean):
                new_href = format_href(rel, target) + (frag if "#" not in target else "")
                if new_href != href:
                    stats["redir"] += 1
                    return f"<a{a1} href={q}{new_href}{q}{a2}>{inner}</a>"
                return m.group(0)

        if exists_on_disk(abs_p) or key in redirs:
            return m.group(0)

        attrs_all = a1 + a2
        if "bus-row" in attrs_all:
            stats["unwrapped"] += 1
            return f'<div{a1}{a2}>{inner}</div>'
        if any(cls in attrs_all for cls in ("rel-chip", "via-chip", "place-card", "op-card")):
            stats["removed"] += 1
            return ""
        stats["unwrapped"] += 1
        return inner

    new_text = ANCHOR_RE.sub(repl, text)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
    return stats


def main():
    redirs = load_redirects()
    paths = sorted(set(
        [Path(p) for p in glob.glob(str(ROOT / "*.html"))]
        + [Path(p) for p in glob.glob(str(ROOT / "bus-time-table" / "*.html"))]
        + [Path(p) for p in glob.glob(str(ROOT / "via" / "*.html"))]
        + [Path(p) for p in glob.glob(str(ROOT / "guides" / "*.html"))]
    ))
    tot = {"files": 0, "redir": 0, "removed": 0, "unwrapped": 0}
    for p in paths:
        if p.name == "admin.html" or p.name.startswith("google"):
            continue
        st = fix_file(p, redirs)
        if st["redir"] or st["removed"] or st["unwrapped"]:
            tot["files"] += 1
            tot["redir"] += st["redir"]
            tot["removed"] += st["removed"]
            tot["unwrapped"] += st["unwrapped"]
    print(
        f"fix_internal_links: files={tot['files']}, "
        f"canonicalized_redirects={tot['redir']}, removed_dead_chips={tot['removed']}, unwrapped={tot['unwrapped']}"
    )


if __name__ == "__main__":
    main()
