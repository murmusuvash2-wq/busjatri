#!/usr/bin/env python3
"""Generate unified BusJatri Option-B brand emblem assets:
3/4 Perspective Express Coach + Dual Tapered Heritage Swooshes.

Produces visually identical emblems across:
  - favicon.svg
  - favicon.png (48x48, transparent background)
  - logo.png (192x192, transparent background)
  - apple-touch-icon.png (180x180, cream card + centered emblem)
  - icons/icon-192.png & icons/icon-512.png (transparent background)
  - icons/icon-maskable-192.png & icons/icon-maskable-512.png (amber maskable)

Pure Python (4x4 supersampled anti-aliasing + zlib PNG writer); deterministic.
"""

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CREAM = (255, 252, 244, 255)      # #fffcf4
SAND_RIM = (232, 214, 174, 255)   # #e8d6ae
AMBER_TOP = (224, 154, 48)        # #e09a30
AMBER_BOT = (161, 59, 46)         # #a13b2e terracotta fade
ESPRESSO = (33, 28, 22, 255)      # #211c16
TERRACOTTA = (161, 59, 46, 255)   # #a13b2e
GOLD = (245, 197, 90, 255)        # #f5c55a
AMBER_SOLID = (214, 145, 45, 255) # #d6912d

# Polygon primitives shared between rasterizer and SVG
COACH_BODY = [
    (12.4, 24.4),
    (13.6, 21.8),
    (25.0, 15.8),
    (36.8, 14.7),
    (46.5, 15.8),
    (48.8, 18.6),
    (49.2, 39.8),
    (47.2, 42.2),
    (25.6, 42.5),
    (12.4, 39.8),
]

ROOF_SHIM = [
    (14.5, 22.0),
    (25.4, 16.5),
    (36.8, 15.5),
    (45.5, 16.4),
    (45.2, 17.5),
    (36.8, 16.6),
    (25.7, 17.6),
    (15.0, 22.8),
]

SIDE_WIN_1 = [(13.8, 25.4), (16.5, 24.2), (16.5, 31.0), (13.8, 31.3)]
SIDE_WIN_2 = [(17.5, 23.7), (20.4, 22.4), (20.4, 30.8), (17.5, 31.0)]
SIDE_WIN_3 = [(21.4, 21.9), (24.5, 20.6), (24.5, 30.6), (21.4, 30.8)]

FLANK_STRIPE_GOLD = [(12.4, 33.6), (25.6, 32.0), (25.6, 33.4), (12.4, 34.9)]
FLANK_STRIPE_TER = [(12.4, 34.7), (25.6, 33.2), (25.6, 35.6), (12.4, 36.7)]


def _in_round_rect(x, y, x0, y0, w, h, r):
    if x < x0 or x > x0 + w or y < y0 or y > y0 + h:
        return False
    cx = min(max(x, x0 + r), x0 + w - r)
    cy = min(max(y, y0 + r), y0 + h - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def _in_poly(x, y, pts):
    inside = False
    n = len(pts)
    x1, y1 = pts[-1]
    for x2, y2 in pts:
        if ((y2 > y) != (y1 > y)) and (x < (x1 - x2) * (y - y2) / ((y1 - y2) or 1e-9) + x2):
            inside = not inside
        x1, y1 = x2, y2
    return inside


def _blend(dst, src):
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


def _sample_pixel(nx, ny, mode="circle"):
    if mode == "maskable":
        t = max(0.0, min(1.0, (ny * 0.7 + nx * 0.3) / 64.0))
        bg = (
            int(round(AMBER_TOP[0] * (1 - t) + AMBER_BOT[0] * t)),
            int(round(AMBER_TOP[1] * (1 - t) + AMBER_BOT[1] * t)),
            int(round(AMBER_TOP[2] * (1 - t) + AMBER_BOT[2] * t)),
            255,
        )
        ux = 32.0 + (nx - 32.0) / 0.78
        uy = 32.0 + (ny - 32.0) / 0.78
    elif mode == "apple":
        ux = 32.0 + (nx - 32.0) / 0.86
        uy = 32.0 + (ny - 32.0) / 0.86
        bg = CREAM
    else:
        ux, uy = nx, ny
        bg = (0, 0, 0, 0)

    c = bg
    d_center = math.hypot(ux - 32.0, uy - 32.0)

    # Central crisp warm-cream emblem badge filling inside the outer swooshes
    if d_center <= 28.4:
        c = CREAM
        if 27.6 <= d_center <= 28.4:
            c = _blend(c, SAND_RIM)

    # Subtle horizon road line beneath coach wheels
    if _in_round_rect(ux, uy, 16.0, 46.6, 31.0, 1.8, 0.9):
        c = AMBER_SOLID

    # Right outer rear-view mirror + mirror arm
    if _in_round_rect(ux, uy, 48.0, 22.4, 3.2, 1.2, 0.5) or _in_round_rect(ux, uy, 50.0, 21.0, 2.7, 6.0, 1.2):
        c = ESPRESSO

    # Front wheels (peeking below chassis)
    if _in_round_rect(ux, uy, 27.5, 41.2, 5.2, 4.4, 1.8) or _in_round_rect(ux, uy, 42.5, 41.0, 4.8, 4.4, 1.8):
        c = ESPRESSO

    # Main 3/4 perspective coach shell
    if _in_poly(ux, uy, COACH_BODY):
        c = ESPRESSO
        if _in_poly(ux, uy, ROOF_SHIM):
            c = CREAM
        elif _in_poly(ux, uy, SIDE_WIN_1) or _in_poly(ux, uy, SIDE_WIN_2) or _in_poly(ux, uy, SIDE_WIN_3):
            c = CREAM
        elif _in_poly(ux, uy, FLANK_STRIPE_GOLD):
            c = AMBER_SOLID
        elif _in_poly(ux, uy, FLANK_STRIPE_TER):
            c = TERRACOTTA
        # Destination LED board strip
        elif _in_round_rect(ux, uy, 30.8, 17.5, 12.6, 2.1, 1.0):
            c = GOLD
        # Panoramic 2-pane split front windshield
        elif _in_round_rect(ux, uy, 27.5, 20.8, 19.2, 10.1, 2.2):
            if 36.5 <= ux <= 37.8:
                c = ESPRESSO
            else:
                c = CREAM
        # Front express livery belt (gold top edge + terracotta strip)
        elif _in_round_rect(ux, uy, 25.6, 32.0, 23.6, 1.4, 0.3):
            c = AMBER_SOLID
        elif _in_round_rect(ux, uy, 25.6, 33.2, 23.6, 2.4, 0.3):
            c = TERRACOTTA
        # Twin round gold headlamps + front grille bars
        elif math.hypot(ux - 30.2, uy - 38.6) <= 2.1 or math.hypot(ux - 44.6, uy - 38.6) <= 2.1:
            c = AMBER_SOLID
            if math.hypot(ux - 30.2, uy - 38.6) <= 1.3 or math.hypot(ux - 44.6, uy - 38.6) <= 1.3:
                c = GOLD
        elif _in_round_rect(ux, uy, 34.0, 37.5, 6.8, 1.1, 0.5) or _in_round_rect(ux, uy, 34.8, 39.3, 5.2, 1.1, 0.5):
            c = CREAM

    # Rear left wheel cutout (drawn on top of lower flank for crisp separation)
    d_wheel = math.hypot(ux - 18.8, uy - 40.4)
    if d_wheel <= 4.3:
        c = CREAM
    if d_wheel <= 3.4:
        c = ESPRESSO
    if d_wheel <= 1.4:
        c = AMBER_SOLID
    if d_wheel <= 0.65:
        c = ESPRESSO

    # Dual tapered outer heritage swooshes (overlapping crescent tips)
    # 1. Bottom-Right Amber -> Terracotta Swoosh
    if math.hypot(ux - 33.0, uy - 33.0) <= 30.8 and math.hypot(ux - 30.9, uy - 30.9) >= 30.0:
        t = max(0.0, min(1.0, (uy * 0.75 + ux * 0.25) / 64.0))
        c = (
            int(round(AMBER_TOP[0] * (1 - t) + AMBER_BOT[0] * t)),
            int(round(AMBER_TOP[1] * (1 - t) + AMBER_BOT[1] * t)),
            int(round(AMBER_TOP[2] * (1 - t) + AMBER_BOT[2] * t)),
            255,
        )
    # 2. Top-Left Deep Espresso Swoosh
    if math.hypot(ux - 31.0, uy - 31.0) <= 30.8 and math.hypot(ux - 33.1, uy - 33.1) >= 30.0:
        c = ESPRESSO

    return c


def render_png(size, out_path, mode="circle", ss=4):
    rows = bytearray()
    inv_ss2 = 1.0 / (ss * ss)
    offsets = [(i + 0.5) / ss for i in range(ss)]
    for py in range(size):
        rows.append(0)
        for px in range(size):
            r_sum = g_sum = b_sum = a_sum = 0.0
            for oy in offsets:
                ny = (py + oy) * 64.0 / size
                for ox in offsets:
                    nx = (px + ox) * 64.0 / size
                    cr, cg, cb, ca = _sample_pixel(nx, ny, mode=mode)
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


def _pts(poly):
    return " ".join(f"{x:g},{y:g}" for x, y in poly)


SVG_CONTENT = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="bjSwAmb" x1="25%" y1="0%" x2="75%" y2="100%">
      <stop offset="0%" stop-color="#e09a30"/>
      <stop offset="100%" stop-color="#a13b2e"/>
    </linearGradient>
  </defs>
  <circle cx="32" cy="32" r="28.4" fill="#fffcf4" stroke="#e8d6ae" stroke-width="0.8"/>
  <rect x="16.0" y="46.6" width="31.0" height="1.8" rx="0.9" fill="#d6912d"/>
  <rect x="48.0" y="22.4" width="3.2" height="1.2" rx="0.5" fill="#211c16"/>
  <rect x="50.0" y="21.0" width="2.7" height="6.0" rx="1.2" fill="#211c16"/>
  <rect x="27.5" y="41.2" width="5.2" height="4.4" rx="1.8" fill="#211c16"/>
  <rect x="42.5" y="41.0" width="4.8" height="4.4" rx="1.8" fill="#211c16"/>
  <polygon points="{_pts(COACH_BODY)}" fill="#211c16"/>
  <polygon points="{_pts(ROOF_SHIM)}" fill="#fffcf4"/>
  <polygon points="{_pts(SIDE_WIN_1)}" fill="#fffcf4"/>
  <polygon points="{_pts(SIDE_WIN_2)}" fill="#fffcf4"/>
  <polygon points="{_pts(SIDE_WIN_3)}" fill="#fffcf4"/>
  <polygon points="{_pts(FLANK_STRIPE_GOLD)}" fill="#d6912d"/>
  <polygon points="{_pts(FLANK_STRIPE_TER)}" fill="#a13b2e"/>
  <rect x="30.8" y="17.5" width="12.6" height="2.1" rx="1.0" fill="#f5c55a"/>
  <rect x="27.5" y="20.8" width="19.2" height="10.1" rx="2.2" fill="#fffcf4"/>
  <rect x="36.5" y="20.8" width="1.3" height="10.1" fill="#211c16"/>
  <rect x="25.6" y="32.0" width="23.6" height="1.4" rx="0.3" fill="#d6912d"/>
  <rect x="25.6" y="33.2" width="23.6" height="2.4" rx="0.3" fill="#a13b2e"/>
  <circle cx="30.2" cy="38.6" r="2.1" fill="#d6912d"/><circle cx="30.2" cy="38.6" r="1.3" fill="#f5c55a"/>
  <circle cx="44.6" cy="38.6" r="2.1" fill="#d6912d"/><circle cx="44.6" cy="38.6" r="1.3" fill="#f5c55a"/>
  <rect x="34.0" y="37.5" width="6.8" height="1.1" rx="0.5" fill="#fffcf4"/>
  <rect x="34.8" y="39.3" width="5.2" height="1.1" rx="0.5" fill="#fffcf4"/>
  <circle cx="18.8" cy="40.4" r="4.3" fill="#fffcf4"/>
  <circle cx="18.8" cy="40.4" r="3.4" fill="#211c16"/>
  <circle cx="18.8" cy="40.4" r="1.4" fill="#d6912d"/>
  <circle cx="18.8" cy="40.4" r="0.65" fill="#211c16"/>
  <path d="M 46.84 5.48 A 30.8 30.8 0 1 1 5.48 46.84 A 30.0 30.0 0 1 0 46.84 5.48 Z" fill="url(#bjSwAmb)"/>
  <path d="M 17.16 58.52 A 30.8 30.8 0 1 1 58.52 17.16 A 30.0 30.0 0 1 0 17.16 58.52 Z" fill="#211c16"/>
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
    print("Built Option-B BusJatri emblem across SVG, PNGs & PWA icons.")


if __name__ == "__main__":
    main()
