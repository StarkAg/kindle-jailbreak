#!/usr/bin/env python3
"""home_screen.py - Render the custom Kindle HOME / launcher screen.

Full-screen 600x800 grayscale PNG: a header with SHIV ERP and a reserved clock
box (the live HH:MM:SS clock is painted there every second by fbink, not baked
in), a big "Home" title, and two large tap-cards - Page 1 (Voucher Queue) and
Page 2 (Stopwatch). The card rectangles double as the touch hit-boxes; their
coordinates are emitted to stdout as JSON so the shell launcher stays in sync
with the drawing (no magic numbers duplicated across files).

Usage:
  python3 home_screen.py --width 600 --height 800 out.png
Prints a JSON line to stdout: {"clock": [x0,y0,x1,y1], "cards": {...}}
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")

BLACK, INK, GRAY, MID, HAIR, LIGHT, CARD, WHITE = 0, 28, 110, 150, 196, 214, 236, 255

_FONT_DIRS = [
    os.environ.get("VQ_FONTS", ""),
    FONTS,
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/TTF",
]
_font_cache = {}


def _font_path(name):
    for d in _FONT_DIRS:
        if d and os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    return name


def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(_font_path(name), size)
    return _font_cache[key]


def draw_tracked(d, xy, s, f, fill, tracking=0):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def card(d, x0, y0, x1, y1, title, sub, width):
    # Soft card with a hairline border and a right chevron.
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, outline=INK, width=2)
    pad = 30
    tf = font(True, 38)
    d.text((x0 + pad, y0 + 26), title, font=tf, fill=BLACK)
    sf = font(False, 20)
    d.text((x0 + pad, y0 + 80), sub, font=sf, fill=GRAY)
    # Chevron ">" on the right, vertically centred.
    cy = (y0 + y1) // 2
    cx = x1 - 40
    d.line([(cx, cy - 14), (cx + 14, cy), (cx, cy + 14)], fill=MID, width=3, joint="curve")


def render(width=600, height=800, out="home.png"):
    img = Image.new("L", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    M = 46
    right = width - M

    # ---- Header ----------------------------------------------------------
    hf = font(True, 15)
    draw_tracked(d, (M, 44), "SHIV ERP", hf, GRAY, tracking=4)
    # Reserved clock box (top-right); fbink paints HH:MM:SS here each second.
    clock_box = [356, 36, right, 70]
    d.line([(M, 84), (right, 84)], fill=HAIR, width=1)

    # ---- Title -----------------------------------------------------------
    d.text((M - 2, 104), "Home", font=font(True, 62), fill=BLACK)
    d.text((M, 186), "Tap a card to open", font=font(False, 20), fill=MID)

    # ---- Cards -----------------------------------------------------------
    cx0, cx1 = M, right
    c1 = [cx0, 250, cx1, 452]
    c2 = [cx0, 486, cx1, 688]
    card(d, c1[0], c1[1], c1[2], c1[3], "Voucher Queue",
         "Live stock (Symbiotec) + queue status", width)
    card(d, c2[0], c2[1], c2[2], c2[3], "Stopwatch",
         "Count up - updates every second", width)
    # Small index numerals in each card corner.
    nf = font(True, 15)
    d.text((cx1 - 74, c1[1] + 30), "PAGE 1", font=nf, fill=LIGHT)
    d.text((cx1 - 74, c2[1] + 30), "PAGE 2", font=nf, fill=LIGHT)

    # ---- Footer ----------------------------------------------------------
    d.line([(M, height - 78), (right, height - 78)], fill=HAIR, width=1)
    d.text((M, height - 58), "SHIV ERP  -  custom home", font=font(False, 17), fill=GRAY)

    img.save(out)
    return {"clock": clock_box, "cards": {"page1": c1, "page2": c2}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="home.png")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()
    meta = render(width=a.width, height=a.height, out=a.out)
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
