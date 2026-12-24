#!/usr/bin/env python3
"""stopwatch_screen.py - Render the STATIC chrome for the Kindle stopwatch page.

This draws everything that does NOT change each second: the header, the big
"Stopwatch" title, the "ELAPSED" label, a footer, and a clear full-width band
in the vertical centre reserved for the live time. The ticking time itself is
painted into that band every second by fbink (fast A2 waveform) - rendering a
full PNG at 1 Hz would flash the e-ink panel, so the chrome is drawn once and
only the digits refresh.

Usage:
  python3 stopwatch_screen.py --since "01:05" out.png
  python3 stopwatch_screen.py --since "01:05" --width 600 --height 800 out.png

The reserved time band is y in [BAND_TOP, BAND_BOTTOM]; fbink prints the time
centred at the screen middle (-M) which lands inside it.
"""
import argparse
import os
import time

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")

# Grayscale palette (0 = black, 255 = white).
BLACK, INK, GRAY, MID, HAIR, LIGHT, CARD, WHITE = 0, 28, 110, 150, 196, 214, 236, 255

# Vertical band left clear for the live time (must match fbink placement).
BAND_TOP, BAND_BOTTOM = 318, 486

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


def render(since="", width=600, height=800, out="screen.png"):
    img = Image.new("L", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    M = 46
    right = width - M
    now = time.strftime("%H:%M")

    # ---- Header ----------------------------------------------------------
    hf = font(True, 15)
    # "< SHIV ERP": chevron marks the top-left as back-to-home (see home.sh).
    draw_tracked(d, (M, 44), "< SHIV ERP", hf, INK, tracking=3)
    pf = font(False, 15)
    pg = "PAGE 2"
    d.text((right - d.textlength(pg, font=pf), 44), pg, font=pf, fill=GRAY)
    d.line([(M, 74), (right, 74)], fill=HAIR, width=1)

    # ---- Title -----------------------------------------------------------
    tf = font(True, 66)
    d.text((M - 2, 96), "Stopwatch", font=tf, fill=BLACK)

    # Status pill: RUNNING with a filled dot.
    pill_y = 178
    lf = font(True, 13)
    label = "RUNNING"
    lw = d.textlength(label, font=lf) + 3 * (len(label) - 1)
    pw = int(26 + 14 + lw + 20)
    d.rounded_rectangle([M, pill_y, M + pw, pill_y + 30], radius=15, outline=INK, width=2)
    d.ellipse([M + 16, pill_y + 11, M + 24, pill_y + 19], fill=BLACK)
    draw_tracked(d, (M + 34, pill_y + 8), label, lf, INK, tracking=3)

    # ---- (reserved time band stays white) --------------------------------
    # Hairlines frame the band subtly, flush to the margins.
    d.line([(M, BAND_TOP - 2), (right, BAND_TOP - 2)], fill=LIGHT, width=1)
    d.line([(M, BAND_BOTTOM + 2), (right, BAND_BOTTOM + 2)], fill=LIGHT, width=1)

    # ---- Label below the band -------------------------------------------
    el = font(True, 15)
    txt = "ELAPSED"
    tw = d.textlength(txt, font=el) + 4 * (len(txt) - 1)
    draw_tracked(d, ((width - tw) / 2, BAND_BOTTOM + 26), txt, el, GRAY, tracking=4)

    sub = font(False, 20)
    s2 = "hours : minutes : seconds"
    d.text(((width - d.textlength(s2, font=sub)) / 2, BAND_BOTTOM + 54), s2, font=sub, fill=MID)

    # ---- Footer ----------------------------------------------------------
    d.line([(M, height - 86), (right, height - 86)], fill=HAIR, width=1)
    ff = font(False, 17)
    foot = "Counting since " + (since or now) + "  -  updates every second"
    d.text((M, height - 66), foot, font=ff, fill=GRAY)

    img.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="stopwatch.png")
    ap.add_argument("--since", default="")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()
    render(since=a.since, width=a.width, height=a.height, out=a.out)
    print(a.out)


if __name__ == "__main__":
    main()
