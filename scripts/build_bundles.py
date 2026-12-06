#!/usr/bin/env python3
"""Build single-file CSS and JS bundles for the BusJatri homepage (index.html).

Reduces 4 CSS + 12 JS HTTP roundtrips on initial page load down to 1 CSS + 1 JS
request while keeping every individual css/*.css and js/*.js file intact for
static subpages and automated tests.

Idempotent: only rewrites bundles when contents actually change.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS_FILES = [
    "style.css",
    "extras.css",
    "bus-page.css",
    "ux-fixes.css",
]

JS_FILES = [
    "lang.js",
    "time-overrides.js",
    "app.js",
    "extras.js",
    "bus-page.js",
    "lang-persist.js",
    "ux-fixes.js",
    "stop-search-all.js",
    "alt-route.js",
    "pwa-install.js",
    "hdr.js",
    "cookie-consent.js",
]


def _write_if_changed(path, text):
    data = text.encode("utf-8")
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if fh.read() == data:
                return False
    with open(path, "wb") as fh:
        fh.write(data)
    return True


def main():
    css_parts = []
    for name in CSS_FILES:
        p = os.path.join(ROOT, "css", name)
        with open(p, encoding="utf-8") as fh:
            css_parts.append(f"/* === {name} === */\n" + fh.read().strip())
    css_bundle_path = os.path.join(ROOT, "css", "app.bundle.css")
    css_changed = _write_if_changed(css_bundle_path, "\n\n".join(css_parts) + "\n")

    js_parts = []
    for name in JS_FILES:
        p = os.path.join(ROOT, "js", name)
        with open(p, encoding="utf-8") as fh:
            js_parts.append(f"/* === {name} === */\n" + fh.read().strip())
    js_bundle_path = os.path.join(ROOT, "js", "app.bundle.js")
    js_changed = _write_if_changed(js_bundle_path, "\n;\n".join(js_parts) + "\n")

    print(
        f"build_bundles: css={'updated' if css_changed else 'ok'} "
        f"({os.path.getsize(css_bundle_path)/1024:.1f} KB), "
        f"js={'updated' if js_changed else 'ok'} "
        f"({os.path.getsize(js_bundle_path)/1024:.1f} KB)"
    )


if __name__ == "__main__":
    main()
