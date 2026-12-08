"""Shared inline SVG icon helper for BusJatri HTML generators (no emojis)."""

_PATHS = {
    "bus": (
        '<path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/>'
        '<path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/>'
        '<circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>'
    ),
    "clock": '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
    "ruler": (
        '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/>'
        '<path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>'
    ),
    "wallet": (
        '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/>'
        '<path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>'
    ),
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "building": (
        '<path d="M3 21h18"/><path d="M5 21V9l7-4 7 4v12"/>'
        '<path d="M9 21v-6h6v6"/><path d="M9 11h.01"/><path d="M15 11h.01"/>'
    ),
    "landmark": (
        '<line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/>'
        '<line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/>'
        '<line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/>'
    ),
    "train": (
        '<rect x="4" y="3" width="16" height="16" rx="2"/><path d="M4 11h16"/>'
        '<path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/>'
        '<circle cx="8" cy="15" r="1"/><circle cx="16" cy="15" r="1"/>'
    ),
    "plane": (
        '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>'
    ),
    "beach": (
        '<path d="M22 12a10.06 10.06 1 0 0-20 0Z"/><path d="M12 12v8a2 2 0 0 0 4 0"/>'
        '<path d="M12 2v1"/>'
    ),
    "mountain": '<path d="m8 3 4 8 5-5 5 15H2L8 3z"/>',
    "trees": (
        '<path d="M10 10v.2A3 3 0 0 1 8.9 16H5a3 3 0 0 1-1-5.8V10a3 3 0 0 1 6 0Z"/>'
        '<path d="M7 16v6"/><path d="M13 19v3"/><path d="M12 19h8.3a1 1 0 0 0 .7-1.7L18 14h.3a1 1 0 0 0 .7-1.7L16 9h.2a1 1 0 0 0 .8-1.7L13 3l-1.4 1.5"/>'
    ),
    "ticket": (
        '<path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/>'
        '<path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/>'
    ),
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "refresh": (
        '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/>'
        '<path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>'
    ),
    "route": (
        '<circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/>'
        '<circle cx="18" cy="5" r="3"/>'
    ),
    "anchor": '<circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/>',
    "hotel": (
        '<path d="M18 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2Z"/>'
        '<path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/>'
        '<path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/>'
        '<path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/>'
    ),
    "map": '<polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "lightbulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
}

_EMOJI_TO_ICON = {
    "🚌": "bus",
    "⏰": "clock",
    "🕐": "clock",
    "⏱": "clock",
    "📏": "ruler",
    "💰": "wallet",
    "📍": "map-pin",
    "🚏": "map-pin",
    "🧭": "compass",
    "🏛️": "landmark",
    "🏛": "landmark",
    "🚇": "train",
    "🚆": "train",
    "🚉": "train",
    "✈️": "plane",
    "✈": "plane",
    "🏖️": "beach",
    "🏖": "beach",
    "⛰️": "mountain",
    "⛰": "mountain",
    "🛣️": "route",
    "🛣": "route",
    "🌳": "trees",
    "🌿": "trees",
    "🐘": "trees",
    "🎫": "ticket",
    "ℹ️": "info",
    "ℹ": "info",
    "🔄": "refresh",
    "🏭": "building",
    "🛕": "landmark",
    "🕉️": "landmark",
    "🕉": "landmark",
    "🏺": "landmark",
    "🪷": "star",
    "🕌": "landmark",
    "⚓": "anchor",
    "🥭": "trees",
    "🏞️": "mountain",
    "🏨": "hotel",
    "🗺️": "map",
    "🗺": "map",
    "⭐": "star",
    "💡": "lightbulb",
}


def svg_icon(name: str, size: int = 14, cls: str = "bj-ic", style: str = "") -> str:
    """Return a crisp 1.75px stroke inline SVG icon (safe for headings, pills & cards)."""
    key = _EMOJI_TO_ICON.get(name, name)
    paths = _PATHS.get(key, _PATHS["bus"])
    st = f' style="{style}"' if style else ' style="vertical-align:-0.15em;flex:0 0 auto"'
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" width="{size}" height="{size}" '
        f'fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true"{st}>{paths}</svg>'
    )
