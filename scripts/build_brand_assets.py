#!/usr/bin/env python3
"""Generate unified, theme-matched BusJatri brand emblem assets.

Produces identical Warm Amber (#b8791f) + Espresso (#211c16) + Cream (#fffcf4)
emblems across:
  - favicon.svg
  - favicon.png (48x48, transparent circle)
  - logo.png (192x192, transparent circle)
  - apple-touch-icon.png (180x180, opaque cream card + centered amber badge)
  - icons/icon-192.png & icons/icon-512.png (transparent circle)
  - icons/icon-maskable-192.png & icons/icon-maskable-512.png (maskable safe-zone)

Pure Python (4x4 supersampled anti-aliasing + zlib PNG writer); deterministic.
"""

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Color palette aligned with design/tokens.css
CREAM = (255, 252, 244, 255)       # #fffcf4
BG_CREAM = (245, 239, 225, 255)    # #f5efe1
AMBER_TOP = (214, 145, 45)         # #d6912d
AMBER_BOT = (142, 86, 16)          # #8e5610
RIM_GOLD = (247, 226, 178, 255)    # soft warm gold ring
ESPRESSO = (33, 28, 22, 255)       # #211c16
MAROON = (161, 59, 46, 255)        # #a13b2e
AMBER_LAMP = (246, 198, 92, 255)   # headlamp gold


def _blend(dst, src):
    """Alpha-composite src over dst (both RGBA 0..255 tuples)."""
    sa = src[3] / 255.0
    if sa <= 0:
        return dst
    if sa >= 1.0:
        return src
    da = dst[3] / 255.0
    out_a = sa + da * (1.0 - sa)
    if out_a <= 0:
        return (0, 0, 0, 0)
    r = int(round((src[0] * sa + dst[0] * da * (1.0 - sa)) / out_a))
    g = int(round((src[1] * sa + dst[1] * da * (1.0 - sa)) / out_a))
    b = int(round((src[2] * sa + dst[2] * da * (1.0 - sa)) / out_a))
    return (r, g, b, int(round(out_a * 255)))


def _in_round_rect(x, y, x0, y0, w, h, r):
    """Exact point-in-rounded-rect test in normalized 0..64 coordinate space."""
    if x < x0 or x > x0 + w or y < y0 or y > y0 + h:
        return False
    cx = min(max(x, x0 + r), x0 + w - r)
    cy = min(max(y, y0 + r), y0 + h - r)
    dx, dy = x - cx, y - cy
    return (dx * dx + dy * dy) <= r * r


def _sample_pixel(nx, ny, mode="circle"):
    """Evaluate exact color at normalized point (nx, ny) in 0..64 coordinate space."""
    # Map maskable safe zone (zoom emblem slightly inward into central 80%)
    if mode == "maskable":
        # Background gradient across entire canvas
        t = max(0.0, min(1.0, (ny * 0.75 + nx * 0.25) / 64.0))
        bg = (
            int(round(AMBER_TOP[0] * (1 - t) + AMBER_BOT[0] * t)),
            int(round(AMBER_TOP[1] * (1 - t) + AMBER_BOT[1] * t)),
            int(round(AMBER_TOP[2] * (1 - t) + AMBER_BOT[2] * t)),
            255,
        )
        # Scale motif coordinates into inner 78% around center (32, 32)
        ux = 32.0 + (nx - 32.0) / 0.78
        uy = 32.0 + (ny - 32.0) / 0.78
    elif mode == "apple":
        ux = 32.0 + (nx - 32.0) / 0.84
        uy = 32.0 + (ny - 32.0) / 0.84
        bg = CREAM
    else:
        ux, uy = nx, ny
        bg = (0, 0, 0, 0)

    dx, dy = ux - 32.0, uy - 32.0
    dist = math.hypot(dx, dy)

    c = bg
    # Outer circular medallion (radius 30.2)
    if dist <= 30.2:
        t = max(0.0, min(1.0, (uy * 0.8 + ux * 0.2) / 64.0))
        med = (
            int(round(AMBER_TOP[0] * (1 - t) + AMBER_BOT[0] * t)),
            int(round(AMBER_TOP[1] * (1 - t) + AMBER_BOT[1] * t)),
            int(round(AMBER_TOP[2] * (1 - t) + AMBER_BOT[2] * t)),
            255,
        )
        c = med
        # Subtle warm gold inner rim ring (radius 27.6 .. 28.9)
        if 27.5 <= dist <= 28.8 and mode != "maskable":
            c = _blend(c, (RIM_GOLD[0], RIM_GOLD[1], RIM_GOLD[2], 175))
        elif 27.5 <= dist <= 28.8 and mode == "maskable":
            c = _blend(c, (RIM_GOLD[0], RIM_GOLD[1], RIM_GOLD[2], 190))

    # Left & Right mirrors (Espresso #211c16)
    if _in_round_rect(ux, uy, 12.2, 20.5, 3.0, 7.2, 1.3) or _in_round_rect(ux, uy, 48.8, 20.5, 3.0, 7.2, 1.3):
        c = CREAM
    if _in_round_rect(ux, uy, 12.9, 21.3, 1.7, 5.6, 0.8) or _in_round_rect(ux, uy, 49.4, 21.3, 1.7, 5.6, 0.8):
        c = ESPRESSO

    # Tires (Espresso #211c16) under coach body
    if _in_round_rect(ux, uy, 18.2, 46.2, 6.2, 5.4, 2.2) or _in_round_rect(ux, uy, 39.6, 46.2, 6.2, 5.4, 2.2):
        c = ESPRESSO

    # Main coach body (Cream #fffcf4 rounded rect)
    if _in_round_rect(ux, uy, 15.8, 13.0, 32.4, 34.4, 6.2):
        c = CREAM
        # Roof destination strip (Espresso #211c16)
        if _in_round_rect(ux, uy, 23.0, 15.0, 18.0, 3.0, 1.4):
            c = ESPRESSO
        # Panoramic split windshield (Espresso)
        elif _in_round_rect(ux, uy, 18.8, 19.8, 26.4, 13.2, 2.6):
            # Center pillar in cream
            if 31.3 <= ux <= 32.7:
                c = CREAM
            else:
                c = ESPRESSO
        # Maroon express livery stripe under windshield
        elif _in_round_rect(ux, uy, 15.8, 35.4, 32.4, 2.8, 0.6):
            c = MAROON
        # Front grille lines (Espresso)
        elif _in_round_rect(ux, uy, 26.5, 40.3, 11.0, 1.3, 0.6) or _in_round_rect(ux, uy, 27.6, 42.6, 8.8, 1.3, 0.6):
            c = ESPRESSO
        # Twin round amber headlamps
        elif math.hypot(ux - 21.2, uy - 41.8) <= 2.2 or math.hypot(ux - 42.8, uy - 41.8) <= 2.2:
            c = AMBER_BOT + (255,)
            if math.hypot(ux - 21.2, uy - 41.8) <= 1.3 or math.hypot(ux - 42.8, uy - 41.8) <= 1.3:
                c = AMBER_LAMP

    # Subtle bottom highway road horizon bar inside medallion
    if dist <= 26.0 and _in_round_rect(ux, uy, 14.0, 52.2, 36.0, 1.8, 0.9):
        c = (RIM_GOLD[0], RIM_GOLD[1], RIM_GOLD[2], 210)

    return c


def render_png(size, out_path, mode="circle", ss=4):
    """Render supersampled RGBA PNG at exact pixel size."""
    rows = bytearray()
    inv_ss2 = 1.0 / (ss * ss)
    offsets = [(i + 0.5) / ss for i in range(ss)]
    for py in range(size):
        rows.append(0)  # filter type 0
        for px in range(size):
            r_sum = g_sum = b_sum = a_sum = 0.0
            for oy in offsets:
                ny = (py + oy) * 64.0 / size
                for ox in offsets:
                    nx = (px + ox) * 64.0 / size
                    cr, cg, cb, ca = _sample_pixel(nx, ny, mode=mode)
                    # Premultiplied accumulation prevents dark fringes on alpha edges
                    a = ca / 255.0
                    r_sum += cr * a
                    g_sum += cg * a
                    b_sum += cb * a
                    a_sum += ca
            a_avg = a_sum * inv_ss2
            if a_avg > 0.5:
                a_norm = a_avg / 255.0
                r = min(255, int(round((r_sum * inv_ss2) / a_norm)))
                g = min(255, int(round((g_sum * inv_ss2) / a_norm)))
                b = min(255, int(round((b_sum * inv_ss2) / a_norm)))
                a = min(255, int(round(a_avg)))
            else:
                r = g = b = a = 0
            rows.extend((r, g, b, a))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(rows), 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(png)


SVG_CONTENT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="bjAmb" x1="12%" y1="0%" x2="88%" y2="100%">
      <stop offset="0%" stop-color="#d6912d"/>
      <stop offset="100%" stop-color="#8e5610"/>
    </linearGradient>
  </defs>
  <circle cx="32" cy="32" r="30.2" fill="url(#bjAmb)"/>
  <circle cx="32" cy="32" r="28.1" fill="none" stroke="#f7e2b2" stroke-opacity="0.72" stroke-width="1.3"/>
  <rect x="12.2" y="20.5" width="3.0" height="7.2" rx="1.3" fill="#fffcf4"/>
  <rect x="12.9" y="21.3" width="1.7" height="5.6" rx="0.8" fill="#211c16"/>
  <rect x="48.8" y="20.5" width="3.0" height="7.2" rx="1.3" fill="#fffcf4"/>
  <rect x="49.4" y="21.3" width="1.7" height="5.6" rx="0.8" fill="#211c16"/>
  <rect x="18.2" y="46.2" width="6.2" height="5.4" rx="2.2" fill="#211c16"/>
  <rect x="39.6" y="46.2" width="6.2" height="5.4" rx="2.2" fill="#211c16"/>
  <rect x="15.8" y="13.0" width="32.4" height="34.4" rx="6.2" fill="#fffcf4"/>
  <rect x="23.0" y="15.0" width="18.0" height="3.0" rx="1.4" fill="#211c16"/>
  <rect x="18.8" y="19.8" width="26.4" height="13.2" rx="2.6" fill="#211c16"/>
  <rect x="31.3" y="19.8" width="1.4" height="13.2" fill="#fffcf4"/>
  <rect x="15.8" y="35.4" width="32.4" height="2.8" rx="0.6" fill="#a13b2e"/>
  <rect x="26.5" y="40.3" width="11.0" height="1.3" rx="0.6" fill="#211c16"/>
  <rect x="27.6" y="42.6" width="8.8" height="1.3" rx="0.6" fill="#211c16"/>
  <circle cx="21.2" cy="41.8" r="2.2" fill="#8e5610"/>
  <circle cx="21.2" cy="41.8" r="1.3" fill="#f6c65c"/>
  <circle cx="42.8" cy="41.8" r="2.2" fill="#8e5610"/>
  <circle cx="42.8" cy="41.8" r="1.3" fill="#f6c65c"/>
  <rect x="14.0" y="52.2" width="36.0" height="1.8" rx="0.9" fill="#f7e2b2" fill-opacity="0.82"/>
</svg>
"""


def main():
    (ROOT / "favicon.svg").write_text(SVG_CONTENT, encoding="utf-8")
    render_png(48, ROOT / "favicon.png", mode="circle", ss=4)
    render_png(192, ROOT / "logo.png", mode="circle", ss=4)
    render_png(180, ROOT / "apple-touch-icon.png", mode="apple", ss=4)
    render_png(192, ROOT / "icons" / "icon-192.png", mode="circle", ss=3)
    render_png(512, ROOT / "icons" / "icon-512.png", mode="circle", ss=2)
    render_png(192, ROOT / "icons" / "icon-maskable-192.png", mode="maskable", ss=3)
    render_png(512, ROOT / "icons" / "icon-maskable-512.png", mode="maskable", ss=2)
    print("Built unified BusJatri logo, favicon.svg, favicon.png, apple-touch-icon.png, and PWA icons.")


if __name__ == "__main__":
    main()
