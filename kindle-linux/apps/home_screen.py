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


# Card list: (key, title, subtitle, tag). The order is the on-screen order and
# the shell launcher's hit-boxes (home.sh) MUST match this layout.
CARDS = [
    ("page1", "Voucher Queue", "Live Symbiotec stock + queue", "1"),
    ("page2", "Stopwatch", "Counts up every second", "2"),
    ("matrix", "Matrix Rain", "Falling-code animation", "3"),
    ("photo", "Photo Art", "Dithered e-ink picture", "4"),
    ("life", "Game of Life", "Cells evolving on screen", "5"),
]

# Vertical layout - keep in lock-step with home.sh.
TOP0 = 170     # top of the first card
CH = 96        # card height
GAP = 20       # gap between cards


def card_box(width, i):
    M = 46
    y0 = TOP0 + i * (CH + GAP)
    return [M, y0, width - M, y0 + CH]


def card(d, x0, y0, x1, y1, title, sub, tag):
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, outline=INK, width=2)
    pad = 28
    d.text((x0 + pad, y0 + 16), title, font=font(True, 32), fill=BLACK)
    d.text((x0 + pad, y0 + 56), sub, font=font(False, 17), fill=GRAY)
    # Right chevron, vertically centred.
    cy = (y0 + y1) // 2
    cx = x1 - 38
    d.line([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12)], fill=MID, width=3, joint="curve")
    # Faint index tag in the top-right of the card.
    d.text((x1 - 34, y0 + 14), tag, font=font(True, 16), fill=LIGHT)


def render(width=600, height=800, out="home.png"):
    img = Image.new("L", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    M = 46
    right = width - M

    # ---- Header ----------------------------------------------------------
    hf = font(True, 15)
    draw_tracked(d, (M, 44), "SHIV ERP", hf, GRAY, tracking=4)
    # Reserved clock box (top-right); fbink paints HH:MM here each minute.
    clock_box = [356, 36, right, 70]
    d.line([(M, 84), (right, 84)], fill=HAIR, width=1)

    # ---- Title -----------------------------------------------------------
    d.text((M - 2, 96), "Home", font=font(True, 48), fill=BLACK)
    d.text((M, 150), "Tap a card to open", font=font(False, 18), fill=MID)

    # ---- Cards -----------------------------------------------------------
    boxes = {}
    for i, (key, title, sub, tag) in enumerate(CARDS):
        b = card_box(width, i)
        boxes[key] = b
        card(d, b[0], b[1], b[2], b[3], title, sub, tag)

    # ---- Footer ----------------------------------------------------------
    fy = TOP0 + len(CARDS) * (CH + GAP) + 2
    d.line([(M, fy), (right, fy)], fill=HAIR, width=1)
    d.text((M, fy + 12), "SHIV ERP  -  custom home", font=font(False, 15), fill=GRAY)

    img.save(out)
    return {"clock": clock_box, "cards": boxes}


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
