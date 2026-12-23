#!/usr/bin/env python3
"""Unify the site footer across every public HTML page.

Replaces legacy pill-row, inline flex, and bare <footer> blocks with the
canonical 3-column bilingual footer from components/footer.py.
Pages that do not load extras.css/app.bundle.css/cstc-city.css also receive
a lightweight <style id="bjFooterCss"> block so the 3-column layout renders
identically everywhere.

Idempotent: safe to re-run.
Usage: python3 scripts/unify_footer.py [--write]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from components.footer import footer_html  # noqa: E402

FOOTER_RE = re.compile(r"<footer\b[^>]*>.*?</footer>", re.S | re.I)

FOOTER_CSS = (
    '<style id="bjFooterCss">'
    '.footer{text-align:center;padding:36px 18px 40px;color:var(--ink-dim);font-size:12.5px;'
    'border-top:1px solid var(--line);margin-top:36px;background:var(--surface,#fffcf4);position:relative;z-index:1}'
    '.footer-brand{display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px;'
    'margin:0 auto 24px;padding-bottom:18px;border-bottom:1px solid var(--line);max-width:640px}'
    '.footer-brand-logo{display:inline-flex;align-items:center;justify-content:center;gap:9px;'
    'font-family:var(--font-display,\'Fraunces\',Georgia,serif);font-size:1.3rem;font-weight:700;color:var(--ink,#211c16);letter-spacing:-.2px;line-height:1}'
    '.footer-brand-logo img{width:38px;height:38px;border-radius:50%;object-fit:contain;display:block}'
    '.footer-brand-logo strong{color:var(--amber-ink,#6b4610);font-weight:700}'
    '.footer-brand-tag{font-size:12.5px;color:var(--ink-dim);margin:0;line-height:1.45}'
    '.footer-cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px 20px;'
    'text-align:left;margin:12px auto 24px;max-width:760px}'
    '.fcol{display:flex;flex-direction:column}'
    '.fcol h4{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--amber-ink);'
    'font-weight:700;margin:0 0 12px;display:flex;align-items:center;gap:6px}'
    '.fcol-links{display:flex;flex-direction:column;gap:3px;align-items:flex-start}'
    '.fcol-links a{display:inline-flex;align-items:center;gap:6px;font-size:13.5px;font-weight:500;'
    'color:var(--ink);text-decoration:none;padding:6px 0;margin:0;min-height:36px;line-height:1.35;'
    'transition:color .16s ease,transform .16s ease}'
    '.fcol-links a:hover,.fcol-links a:active{color:var(--amber-ink);transform:translateX(3px)}'
    '.fcol-links a::before{content:"›";font-size:14px;line-height:1;color:var(--amber);opacity:.6}'
    '.footer-bottom{border-top:1px dashed var(--line);padding-top:20px;margin-top:8px;text-align:center}'
    '.footer p{font-size:12px;line-height:1.7;color:var(--ink-dim);margin:0 auto;max-width:580px}'
    '.footer p strong{color:var(--ink);font-weight:700}'
    '.footer a{color:var(--amber-ink);text-decoration:none}'
    '.footer p a{display:inline-flex;align-items:center;gap:4px;padding:3px 12px;margin-top:4px;'
    'background:var(--surface-2);border:1px solid var(--line);border-radius:999px;font-weight:600;font-size:12px}'
    '@media(max-width:640px){'
    '.footer{padding:28px 16px 36px;margin-top:28px;border-radius:20px 20px 0 0}'
    '.footer-cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 14px;margin:8px auto 18px;width:100%}'
    '.fcol-links a{font-size:13px;min-height:38px}'
    '.footer-cols .fcol:nth-child(3){grid-column:1/-1;border-top:1px dashed var(--line);padding-top:14px;margin-top:2px}'
    '.footer-cols .fcol:nth-child(3) .fcol-links{flex-direction:row;flex-wrap:wrap;gap:8px 16px}'
    '.footer-cols .fcol:nth-child(3) .fcol-links a{padding:5px 0;min-height:36px;font-size:13px;color:var(--ink-dim)}'
    '.footer-cols .fcol:nth-child(3) .fcol-links a::before{content:"•";font-size:10px;color:var(--amber)}'
    '}'
    '</style>'
)

ROOT_FOOT = footer_html("")
SUB_FOOT = footer_html("../")
ABS_FOOT = footer_html("/")


def needs_footer_css(html: str) -> bool:
    if any(x in html for x in ("extras.css", "app.bundle.css", "cstc-city.css", 'id="bjFooterCss"')):
        return False
    return True


def _norm_foot(ft: str) -> str:
    return re.sub(r'\?v=[a-zA-Z0-9._-]+', '', ft).strip()


def is_canonical_footer(cur_ft: str, target_ft: str) -> bool:
    return _norm_foot(cur_ft) == _norm_foot(target_ft)


def process(path: Path, write: bool) -> str:
    html = path.read_text(encoding="utf-8", errors="ignore")
    m = FOOTER_RE.search(html)
    if not m:
        return "no-footer"

    target_foot = ABS_FOOT if path.name == "404.html" else (ROOT_FOOT if path.parent == ROOT else SUB_FOOT)
    new_html = html
    changed = False

    # Preserve #bjContrib line on index.html if present
    cur_foot = m.group(0)
    if 'id="bjContrib"' in cur_foot and 'id="bjContrib"' not in target_foot:
        target_foot = target_foot.replace(
            "    </div>\n  </div>\n</footer>",
            '      <p id="bjContrib" style="font-size:11px;color:var(--ink-dim,#777);margin:6px 0 0"></p>\n    </div>\n  </div>\n</footer>',
            1,
        )

    if not is_canonical_footer(cur_foot, target_foot):
        new_html = new_html[: m.start()] + target_foot + new_html[m.end() :]
        changed = True

    if needs_footer_css(new_html) and "</head>" in new_html:
        idx = new_html.lower().rfind("</head>")
        new_html = new_html[:idx] + FOOTER_CSS + "\n" + new_html[idx:]
        changed = True

    if changed and write:
        path.write_text(new_html, encoding="utf-8")
    return "updated" if changed else "ok"


def main() -> int:
    write = "--write" in sys.argv
    files = (
        sorted(ROOT.glob("*.html"))
        + sorted((ROOT / "bus-time-table").glob("*.html"))
        + sorted((ROOT / "via").glob("*.html"))
        + sorted((ROOT / "guides").glob("*.html"))
    )
    stats = {}
    for p in files:
        if p.name == "admin.html" and p.parent == ROOT:
            continue
        r = process(p, write=write)
        stats[r] = stats.get(r, 0) + 1
    print(f"unify_footer ({'write' if write else 'dry'}):", ", ".join(f"{k}={v}" for k, v in sorted(stats.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
