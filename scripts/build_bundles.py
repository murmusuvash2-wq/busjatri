#!/usr/bin/env python3
"""Build single-file CSS and JS bundles for the BusJatri homepage (index.html).

Reduces 4 CSS + 12 JS HTTP roundtrips on initial page load down to 1 CSS + 1 JS
request while keeping every individual css/*.css and js/*.js file intact for
static subpages and automated tests.

Idempotent: only rewrites bundles when contents actually change.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS_FILES = [
    "style.css",
    "extras.css",
    "bus-page.css",
    "ux-fixes.css",
]

SEO_CSS_FILES = [
    "seo.css",
    "extras.css",
]

JS_FILES = [
    "lang.js",
    "brand-icons.js",
    "time-overrides.js",
    "app.js",
    "extras.js",
    "bus-page.js",
    "lang-persist.js",
    "ux-fixes.js",
    "stop-search-all.js",
    "near-stop.js",
    "suggest-bus.js",
    "alt-route.js",
    "pwa-install.js",
    "hdr.js",
    "cookie-consent.js",
]

SEO_JS_FILES = [
    "lang.js",
    "hdr.js",
    "route-slider.js",
    "cookie-consent.js",
    "suggest-bus.js",
]

_REGEX_KW = frozenset((
    "return", "typeof", "void", "delete", "throw", "case",
    "in", "instanceof", "new", "else", "do", "await", "yield",
))


def minify_css(css):
    """Strip CSS comments outside strings and collapse redundant whitespace."""
    out = []
    i, n = 0, len(css)
    while i < n:
        c = css[i]
        if c in ('"', "'"):
            q = c
            j = i + 1
            while j < n:
                if css[j] == "\\":
                    j += 2
                    continue
                if css[j] == q:
                    j += 1
                    break
                j += 1
            out.append(css[i:j])
            i = j
        elif c == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            out.append(" ")
            i = n if end == -1 else end + 2
        else:
            out.append(c)
            i += 1
    s = "".join(out)
    s = re.sub(r"[ \t\r\n]+", " ", s)
    s = re.sub(r" ?([{};:,>~]) ?", r"\1", s)
    s = s.replace(";}", "}")
    return s.strip()


def _scan_js_expr(s, i, n, stop_brace=False):
    """Lex JS code stripping comments safely while keeping line boundaries (ASI-safe)."""
    out = []
    brace_depth = 0
    # Track what can legally precede a regex literal vs division `/`
    can_regex = True
    while i < n:
        c = s[i]
        if stop_brace and c == "}":
            if brace_depth == 0:
                return "".join(out), i + 1
            brace_depth -= 1
            out.append(c)
            can_regex = False
            i += 1
            continue
        if stop_brace and c == "{":
            brace_depth += 1
            out.append(c)
            can_regex = True
            i += 1
            continue

        # Single / Double quoted strings
        if c in ('"', "'"):
            q = c
            j = i + 1
            while j < n:
                if s[j] == "\\":
                    j += 2
                    continue
                if s[j] == q:
                    j += 1
                    break
                j += 1
            out.append(s[i:j])
            can_regex = False
            i = j
            continue

        # Template literal `...${expr}...`
        if c == "`":
            out.append("`")
            i += 1
            while i < n:
                tc = s[i]
                if tc == "\\":
                    out.append(s[i : i + 2])
                    i += 2
                elif tc == "`":
                    out.append("`")
                    i += 1
                    break
                elif tc == "$" and i + 1 < n and s[i + 1] == "{":
                    out.append("${")
                    sub, i = _scan_js_expr(s, i + 2, n, stop_brace=True)
                    out.append(sub)
                    out.append("}")
                else:
                    out.append(tc)
                    i += 1
            can_regex = False
            continue

        # Comments or regex or division
        if c == "/" and i + 1 < n:
            nc = s[i + 1]
            if nc == "/":
                nl = s.find("\n", i + 2)
                i = n if nl == -1 else nl
                continue
            if nc == "*":
                end = s.find("*/", i + 2)
                blk = s[i:n] if end == -1 else s[i : end + 2]
                out.append("\n" if "\n" in blk else " ")
                i = n if end == -1 else end + 2
                continue
            if can_regex:
                j = i + 1
                in_cls = False
                while j < n:
                    rc = s[j]
                    if rc == "\\":
                        j += 2
                        continue
                    if rc == "[":
                        in_cls = True
                    elif rc == "]" and in_cls:
                        in_cls = False
                    elif rc == "/" and not in_cls:
                        j += 1
                        while j < n and s[j].isalpha():
                            j += 1
                        break
                    elif rc == "\n":
                        break
                    j += 1
                out.append(s[i:j])
                can_regex = False
                i = j
                continue

        # Identifiers / keywords / numbers
        if c.isalpha() or c in ("_", "$"):
            j = i + 1
            while j < n and (s[j].isalnum() or s[j] in ("_", "$")):
                j += 1
            tok = s[i:j]
            out.append(tok)
            can_regex = tok in _REGEX_KW
            i = j
            continue

        if c.isdigit():
            j = i + 1
            while j < n and (s[j].isalnum() or s[j] in (".", "_")):
                j += 1
            out.append(s[i:j])
            can_regex = False
            i = j
            continue

        # Whitespace preserves `can_regex` cleanly (keep `\n`, collapse runs of spaces/tabs)
        if c in (" ", "\t", "\r"):
            j = i + 1
            while j < n and s[j] in (" ", "\t", "\r"):
                j += 1
            # Keep a single space only when both neighbors might join tokens
            if out and not out[-1].endswith((" ", "\n")):
                out.append(" ")
            i = j
            continue

        if c == "\n":
            out.append("\n")
            can_regex = True
            i += 1
            continue

        # Operators / Punctuators
        out.append(c)
        if c in ("(", "[", "{", ",", ";", ":", "?", "=", "!", "~", "&", "|", "^", "<", ">", "*", "%", "/"):
            can_regex = True
        elif c in ("+", "-"):
            # `++` / `--` postfix prevents regex, unary/binary `+` `-` allows it
            prev = s[i - 1] if i > 0 else ""
            can_regex = prev != c
        else:
            can_regex = False
        i += 1
    return "".join(out), i


def minify_js(js):
    """Strip comments and redundant indentation/blank lines without altering JS line structure (ASI-safe)."""
    text, _ = _scan_js_expr(js, 0, len(js), stop_brace=False)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


def _write_if_changed(path, text):
    data = text.encode("utf-8")
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if fh.read() == data:
                return False
    with open(path, "wb") as fh:
        fh.write(data)
    return True


def _build_pair(css_files, css_out_name, js_files, js_out_name):
    css_parts = []
    for name in css_files:
        p = os.path.join(ROOT, "css", name)
        with open(p, encoding="utf-8") as fh:
            css_parts.append(minify_css(fh.read()))
    css_bundle_path = os.path.join(ROOT, "css", css_out_name)
    css_changed = _write_if_changed(css_bundle_path, "\n".join(css_parts) + "\n")

    js_parts = []
    for name in js_files:
        p = os.path.join(ROOT, "js", name)
        with open(p, encoding="utf-8") as fh:
            js_parts.append(minify_js(fh.read()))
    js_bundle_path = os.path.join(ROOT, "js", js_out_name)
    js_changed = _write_if_changed(js_bundle_path, ";\n".join(js_parts) + "\n")
    return css_bundle_path, css_changed, js_bundle_path, js_changed


def main():
    css_bundle_path, css_changed, js_bundle_path, js_changed = _build_pair(
        CSS_FILES, "app.bundle.css", JS_FILES, "app.bundle.js"
    )
    seo_css_path, seo_css_changed, seo_js_path, seo_js_changed = _build_pair(
        SEO_CSS_FILES, "seo.bundle.css", SEO_JS_FILES, "seo.bundle.js"
    )

    print(
        f"build_bundles: css={'updated' if css_changed else 'ok'} "
        f"({os.path.getsize(css_bundle_path)/1024:.1f} KB), "
        f"js={'updated' if js_changed else 'ok'} "
        f"({os.path.getsize(js_bundle_path)/1024:.1f} KB), "
        f"seo_css={'updated' if seo_css_changed else 'ok'} "
        f"({os.path.getsize(seo_css_path)/1024:.1f} KB), "
        f"seo_js={'updated' if seo_js_changed else 'ok'} "
        f"({os.path.getsize(seo_js_path)/1024:.1f} KB)"
    )


if __name__ == "__main__":
    main()
