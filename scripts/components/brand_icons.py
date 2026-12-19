"""
Custom multi-tone SVG brand emblems for West Bengal bus operators & services.

Used by:
  - scripts/gen_operator_pages.py (operator landing page hero crest)
  - scripts/gen_seo_pages.py (Popular Operators pills & official booking bar)
Keep icons visually synced with app/components/brand-icons.js.
"""

BRAND_SVGS = {
    "sbstc": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgSbstc{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#dc5a21"/><stop offset="100%" stop-color="#9e300d"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgSbstc{u})" stroke="rgba(255,244,224,.28)" stroke-width="1"/>'
        '<path d="M9 12c0-2.5 2-4 5-4h12c3 0 5 1.5 5 4v14.5c0 1.4-1.1 2.5-2.5 2.5h-17C10.1 29 9 27.9 9 26.5V12Z" fill="#fff6e8"/>'
        '<path d="M9 19.5h22v4.5H9z" fill="#e05d22" opacity=".92"/>'
        '<rect x="11.5" y="11" width="7.8" height="6.8" rx="1.6" fill="#2c1d13"/>'
        '<rect x="20.7" y="11" width="7.8" height="6.8" rx="1.6" fill="#2c1d13"/>'
        '<rect x="14" y="8.8" width="12" height="1.6" rx=".8" fill="#c94b16"/>'
        '<circle cx="13" cy="26" r="1.9" fill="#f5a623"/><circle cx="27" cy="26" r="1.9" fill="#f5a623"/>'
        '<rect x="16.5" y="25" width="7" height="2.2" rx="1" fill="#4b3222"/>'
        '<rect x="11.5" y="29" width="3" height="2.5" rx=".9" fill="#2c1d13"/><rect x="25.5" y="29" width="3" height="2.5" rx=".9" fill="#2c1d13"/>'
        '</svg>'
    ),
    "wbtc": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgWbtc{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#2268b8"/><stop offset="100%" stop-color="#133d73"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgWbtc{u})" stroke="rgba(220,238,255,.3)" stroke-width="1"/>'
        '<rect x="13" y="7" width="14" height="2.4" rx="1.2" fill="#9bd1ff"/>'
        '<path d="M9.5 12.2c0-2 1.6-3.2 4.2-3.2h12.6c2.6 0 4.2 1.2 4.2 3.2v14.3c0 1.4-1.1 2.5-2.5 2.5H12c-1.4 0-2.5-1.1-2.5-2.5V12.2Z" fill="#f7fbff"/>'
        '<path d="M9.5 20.5h21v4.2h-21z" fill="#1d65b8"/>'
        '<rect x="11.5" y="11" width="17" height="8" rx="2" fill="#10294a"/>'
        '<path d="M12.5 12.2h6l-3 5.5h-3z" fill="#52a5ff" opacity=".28"/>'
        '<circle cx="13" cy="26.4" r="1.7" fill="#ffd166"/><circle cx="27" cy="26.4" r="1.7" fill="#ffd166"/>'
        '<rect x="16.2" y="25.6" width="7.6" height="1.7" rx=".8" fill="#133d73"/>'
        '<rect x="12" y="29" width="2.8" height="2.5" rx=".8" fill="#0d2340"/><rect x="25.2" y="29" width="2.8" height="2.5" rx=".8" fill="#0d2340"/>'
        '</svg>'
    ),
    "nbstc": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgNbstc{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#227948"/><stop offset="100%" stop-color="#114528"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgNbstc{u})" stroke="rgba(215,245,224,.28)" stroke-width="1"/>'
        '<circle cx="29" cy="10.5" r="3" fill="#ffd25a"/>'
        '<path d="M4 23l7.5-9.5 5 5.8 5.2-7.3 7.8 9.2 6.5-5V32H4Z" fill="#195c36" opacity=".65"/>'
        '<path d="M16.5 19.3 21.7 12l4.4 5.2-2.8-1-1.6 1.8-2.2-1.4z" fill="#e9f9ef" opacity=".88"/>'
        '<path d="M9.5 21.5c0-1.6 1.3-2.5 3.3-2.5h14.4c2 0 3.3.9 3.3 2.5v6.8c0 1.2-1 2.2-2.2 2.2H11.7c-1.2 0-2.2-1-2.2-2.2v-6.8Z" fill="#fffaf0"/>'
        '<rect x="11.5" y="20.6" width="17" height="3.8" rx="1.2" fill="#163c27"/>'
        '<path d="M9.5 25.5h21v2.2h-21z" fill="#25804c"/>'
        '<circle cx="13" cy="28.7" r="1.4" fill="#ffb703"/><circle cx="27" cy="28.7" r="1.4" fill="#ffb703"/>'
        '</svg>'
    ),
    "kolkata-city": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgKol{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#c9801d"/><stop offset="100%" stop-color="#8c331e"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgKol{u})" stroke="rgba(255,238,200,.32)" stroke-width="1"/>'
        '<path d="M7 22l4.5-11L15 22M25 22l3.5-11L33 22M11.5 11h17M8.5 16.5h23M15 22l5-5.5L25 22" fill="none" stroke="#ffe5b4" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
        '<path d="M10.5 21.5c0-1.5 1.2-2.5 3-2.5h13c1.8 0 3 1 3 2.5v7c0 1.1-.9 2-2 2h-15c-1.1 0-2-.9-2-2v-7Z" fill="#fff9ee"/>'
        '<rect x="12.5" y="20.6" width="15" height="3.8" rx="1.1" fill="#1e3a5f"/>'
        '<path d="M10.5 25.5h19v2.2h-19z" fill="#236bb5"/>'
        '<circle cx="13.5" cy="28.7" r="1.4" fill="#ffb703"/><circle cx="26.5" cy="28.7" r="1.4" fill="#ffb703"/>'
        '</svg>'
    ),
    "shyamoli": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgShy{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#b5282c"/><stop offset="100%" stop-color="#6e1116"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgShy{u})" stroke="rgba(255,218,140,.35)" stroke-width="1"/>'
        '<path d="M6 17.5C6 13.5 9 11 13.5 11H28c3.6 0 6 2.3 6 5.5v8.8c0 1.2-1 2.2-2.2 2.2H8.2c-1.2 0-2.2-1-2.2-2.2v-7.8Z" fill="#fff7ed"/>'
        '<path d="M6.2 20.5h27.6v2.2H6.2z" fill="#d97706"/>'
        '<path d="M6.2 23.2h27.6v1.4H6.2z" fill="#b5282c"/>'
        '<path d="M8.5 13h17l4.2 5.8H8.5z" fill="#2b1718"/>'
        '<circle cx="12.5" cy="27.8" r="2.6" fill="#2b1718" stroke="#fbbf24" stroke-width="1.2"/>'
        '<circle cx="27.5" cy="27.8" r="2.6" fill="#2b1718" stroke="#fbbf24" stroke-width="1.2"/>'
        '<path d="M10.5 8.5h15l2 1.8h-17z" fill="#fbbf24"/>'
        '</svg>'
    ),
    "volvo-ac": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgVol{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#0f7c8a"/><stop offset="100%" stop-color="#0a3f4a"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgVol{u})" stroke="rgba(165,243,252,.32)" stroke-width="1"/>'
        '<path d="M9.5 11.5C9.5 9.2 11.4 8 14 8h12c2.6 0 4.5 1.2 4.5 3.5v15c0 1.4-1.1 2.5-2.5 2.5H12c-1.4 0-2.5-1.1-2.5-2.5v-15Z" fill="#ecfeff"/>'
        '<rect x="11.5" y="10.2" width="17" height="9.2" rx="2.2" fill="#0d2e36"/>'
        '<path d="M14 14.8l2-2.6m2 2.6l2-2.6" stroke="#67e8f9" stroke-width="1.3" stroke-linecap="round" opacity=".7"/>'
        '<path d="M9.5 21.6h21v2.6h-21z" fill="#0891b2"/>'
        '<circle cx="13" cy="26.4" r="1.6" fill="#67e8f9"/><circle cx="27" cy="26.4" r="1.6" fill="#67e8f9"/>'
        '<path d="M17.2 25.4h5.6l-2.8 2.4z" fill="#0e7490"/>'
        '<rect x="12" y="29" width="2.8" height="2.4" rx=".8" fill="#0a2e36"/><rect x="25.2" y="29" width="2.8" height="2.4" rx=".8" fill="#0a2e36"/>'
        '</svg>'
    ),
    "santosh": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgSan{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#c26513"/><stop offset="100%" stop-color="#7c3609"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgSan{u})" stroke="rgba(254,243,199,.3)" stroke-width="1"/>'
        '<path d="M8 28c4-5 10-7.5 16-7.5 3.2 0 6 .6 8 1.5v5c0 1.4-1.1 2.5-2.5 2.5h-19C9.1 29.5 8 28.9 8 28Z" fill="#fde68a" opacity=".28"/>'
        '<path d="M9.5 13c0-2 1.6-3.5 4-3.5h13c2.4 0 4 1.5 4 3.5v13.2c0 1.3-1 2.3-2.3 2.3H11.8c-1.3 0-2.3-1-2.3-2.3V13Z" fill="#fffbeb"/>'
        '<rect x="11.5" y="12.2" width="17" height="6.8" rx="1.6" fill="#451a03"/>'
        '<path d="M9.5 20.5h21v3.2h-21z" fill="#d97706"/>'
        '<circle cx="13" cy="25.8" r="1.6" fill="#f59e0b"/><circle cx="27" cy="25.8" r="1.6" fill="#f59e0b"/>'
        '<path d="M17.5 10.4h5" stroke="#b45309" stroke-width="1.6" stroke-linecap="round"/>'
        '</svg>'
    ),
    "greenline": (
        '<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="bjgGrn{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#13855d"/><stop offset="100%" stop-color="#0a4d36"/></linearGradient></defs>'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgGrn{u})" stroke="rgba(167,243,208,.32)" stroke-width="1"/>'
        '<path d="M6.5 17c0-3.2 2.4-5.5 6-5.5H28c3.4 0 5.5 2.2 5.5 5.2v8.6c0 1.2-1 2.2-2.2 2.2H8.7c-1.2 0-2.2-1-2.2-2.2V17Z" fill="#f0fdf4"/>'
        '<path d="M7 20.5h26.5v2.4H7z" fill="#10b981"/>'
        '<path d="M8.8 13.4h16.5l4.4 5.5H8.8z" fill="#064e3b"/>'
        '<path d="M12 21.7l5-3m2 3l5-3" stroke="#d1fae5" stroke-width="1.2" stroke-linecap="round"/>'
        '<circle cx="12.5" cy="27.8" r="2.5" fill="#064e3b" stroke="#6ee7b7" stroke-width="1.2"/>'
        '<circle cx="27.5" cy="27.8" r="2.5" fill="#064e3b" stroke="#6ee7b7" stroke-width="1.2"/>'
        '</svg>'
    ),
}


def brand_icon(key: str, size: int = 40, uid_suffix: str = "") -> str:
    k = (key or "").strip().lower().replace("-buses", "")
    alias = {
        "shyamoli-paribahan": "shyamoli",
        "shyamoli paribahan": "shyamoli",
        "volvo": "volvo-ac",
        "volvo ac": "volvo-ac",
        "kolkata": "kolkata-city",
        "kolkata city": "kolkata-city",
        "cstc": "kolkata-city",
    }
    k = alias.get(k, k)
    tpl = BRAND_SVGS.get(k, BRAND_SVGS["sbstc"])
    u = uid_suffix or k.replace("-", "")
    return tpl.format(s=size, u=u)
