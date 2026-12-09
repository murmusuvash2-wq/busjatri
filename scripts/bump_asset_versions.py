#!/usr/bin/env python3
"""Auto cache-bust: stamp every local js/css reference with a content hash.

Runs LAST in every build workflow. For each .html page, every
`.../js/x.js` / `.../css/x.css` reference gets `?v=<8-char hash of the
asset's bytes>`. When an asset changes, its hash changes, every page
that loads it asks for a new URL, and Cloudflare fetches the fresh
file -- no manual version bumping, and the bug cannot silently come
back behind a stale cache.

Idempotent: unchanged assets keep the same hash, so re-runs produce no
diff.
"""
import os, re, hashlib, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def hash_assets():
    h = {}
    for pat in ("js/*.js", "css/*.css", "img/places/*.webp", "founder.webp", "logo.png", "favicon.svg", "favicon.png", "apple-touch-icon.png", "og-image.png"):
        for f in glob.glob(os.path.join(ROOT, pat)):
            rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
            h[rel] = hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
            if "/" not in rel or rel.startswith(("js/", "css/")):
                h[os.path.basename(f)] = h[rel]
    return h

# (src|href= with optional / or ../) js|css|img/places/*.webp|founder.webp|brand-icon with optional ?v=...
REF = re.compile(r'((?:src|href)=["\'](?:/|\.\./)*)((?:(?:js|css)/[A-Za-z0-9_.\-]+\.(?:js|css)|img/places/[A-Za-z0-9_.\-]+\.webp|(?:founder\.webp|logo\.png|favicon\.svg|favicon\.png|apple-touch-icon\.png)))(?:\?v=[A-Za-z0-9_.\-]+)?')
OG_REF = re.compile(r'(content=["\']https://busjatri\.in/)(og-image\.png)(?:\?v=[A-Za-z0-9_.\-]+)?')

def main():
    hashes = hash_assets()
    if not hashes:
        print("cache-bust: no assets found"); return
    pages = refs = 0
    for path in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        if os.sep + ".git" + os.sep in path:
            continue
        s = open(path, encoding="utf-8").read()
        box = {"n": 0}
        def repl(m):
            prefix, rel = m.group(1), m.group(2)
            h = hashes.get(rel) or hashes.get(os.path.basename(rel))
            if not h:
                return m.group(0)
            new = "%s%s?v=%s" % (prefix, rel, h)
            if new != m.group(0):
                box["n"] += 1
            return new
        ns = REF.sub(repl, s)
        ns = OG_REF.sub(repl, ns)
        if ns != s:
            open(path, "w", encoding="utf-8").write(ns)
            pages += 1; refs += box["n"]
    print("cache-bust: %d pages updated, %d refs stamped" % (pages, refs))

if __name__ == "__main__":
    main()
