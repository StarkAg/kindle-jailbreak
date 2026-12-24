#!/usr/bin/env python3
"""voucher_screen.py - Render the Voucher Queue + stock screen for the Kindle.

Produces a grayscale PNG sized for the e-ink panel (default 600x800), designed
for high-contrast e-ink: big type, generous margins, hairline rules, one bold
action card, a large price, and an intraday sparkline.

Usage:
  python3 voucher_screen.py --demo out.png                 # sample data
  python3 voucher_screen.py --data - out.png < data.json   # live data (JSON)
  python3 voucher_screen.py --live out.png                  # fetch + render

The on-device loop fetches data, calls this, then: fbink -g file=out.png
"""
import argparse
import json
import math
import os
import sys
import time

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")

# Grayscale palette (0 = black, 255 = white).
BLACK, INK, GRAY, MID, HAIR, LIGHT, CARD, WHITE = 0, 28, 110, 150, 196, 214, 236, 255

# Font search path: bundled fonts first, then the chroot's system DejaVu.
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
    return name  # let PIL raise a clear error


def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(_font_path(name), size)
    return _font_cache[key]


def text_w(d, s, f, tracking=0):
    w = d.textlength(s, font=f)
    if tracking:
        w += tracking * max(0, len(s) - 1)
    return w


def draw_tracked(d, xy, s, f, fill, tracking=0):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def has_glyph(ch, size=20):
    try:
        f = font(False, size)
        return f.getmask(ch).getbbox() is not None
    except Exception:
        return False


def render(data, width=600, height=800, out="screen.png"):
    img = Image.new("L", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    M = 46
    cw = width - 2 * M
    right = width - M

    vq = data.get("voucher", {})
    st = data.get("stock", {})
    now = data.get("time") or time.strftime("%H:%M")

    # ---- Header -----------------------------------------------------------
    hf = font(True, 15)
    # "< SHIV ERP": the chevron marks the top-left as the back-to-home button
    # (home.sh routes a tap in the top-left corner back to the launcher).
    draw_tracked(d, (M, 44), "< SHIV ERP", hf, GRAY, tracking=4)
    tf = font(False, 15)
    d.text((right - text_w(d, now, tf), 44), now, font=tf, fill=GRAY)
    d.line([(M, 74), (right, 74)], fill=HAIR, width=1)

    # ---- Title ------------------------------------------------------------
    d.text((M, 92), "Voucher Queue", font=font(True, 46), fill=BLACK)

    # status pill
    running = bool(vq.get("running"))
    pill = "RUNNING" if running else "IDLE"
    pf = font(True, 13)
    pad, dotr = 14, 5
    pw = dotr * 2 + 10 + text_w(d, pill, pf, 2) + pad * 2
    px0, py0 = M, 154
    px1, py1 = M + pw, 154 + 30
    d.rounded_rectangle([px0, py0, px1, py1], radius=15, outline=INK, width=2)
    cy = (py0 + py1) // 2
    if running:
        d.ellipse([px0 + pad, cy - dotr, px0 + pad + 2 * dotr, cy + dotr], fill=BLACK)
    else:
        d.ellipse([px0 + pad, cy - dotr, px0 + pad + 2 * dotr, cy + dotr], outline=INK, width=2)
    draw_tracked(d, (px0 + pad + 2 * dotr + 10, cy - 8), pill, pf, INK, tracking=2)

    # ---- Action card ------------------------------------------------------
    ay0, ay1 = 200, 300
    if running:
        d.rounded_rectangle([M, ay0, right, ay1], radius=18, outline=BLACK, width=2)
        label, lf, lfill = "VOUCHER QUEUE RUNNING", font(True, 24), BLACK
        sub = "since " + (vq.get("since") or now)
        subfill = GRAY
    else:
        d.rounded_rectangle([M, ay0, right, ay1], radius=18, fill=BLACK)
        label, lf, lfill = "START VOUCHER QUEUE", font(True, 26), WHITE
        sub = vq.get("hint") or "tap the Voucher Queue book"
        subfill = LIGHT
    d.text((M + cw / 2 - text_w(d, label, lf) / 2, ay0 + 28), label, font=lf, fill=lfill)
    sf = font(False, 14)
    d.text((M + cw / 2 - text_w(d, sub, sf) / 2, ay0 + 62), sub, font=sf, fill=subfill)

    # ---- Stock section ----------------------------------------------------
    d.line([(M, 342), (right, 342)], fill=HAIR, width=1)

    ticker = st.get("ticker_label", "NSE : SYMBIOTEC")
    draw_tracked(d, (M, 366), ticker.upper(), font(True, 13), GRAY, tracking=3)
    d.text((M, 388), st.get("name", "Symbiotec Pharmalab Ltd"), font=font(False, 19), fill=INK)

    # big price
    cur = st.get("currency", "INR")
    rupee = "\u20b9" if (cur == "INR" and has_glyph("\u20b9")) else ("Rs " if cur == "INR" else ("$" if cur == "USD" else ""))
    price = st.get("price")
    price_s = rupee + ("{:,.2f}".format(price) if price is not None else "--")
    d.text((M, 418), price_s, font=font(True, 62), fill=BLACK)

    # change line with drawn triangle
    chg = st.get("change")
    pct = st.get("pct")
    cy2 = 506
    if chg is not None:
        up = chg >= 0
        t = 11
        tx = M
        if up:
            d.polygon([(tx, cy2 + 2 * t), (tx + t, cy2), (tx + 2 * t, cy2 + 2 * t)], fill=BLACK)
        else:
            d.polygon([(tx, cy2), (tx + 2 * t, cy2), (tx + t, cy2 + 2 * t)], fill=BLACK)
        sign = "+" if up else "-"
        ctext = "{} {:,.2f}   ({}{:.2f}%)".format(sign, abs(chg), sign, abs(pct) if pct is not None else 0)
        d.text((M + 2 * t + 14, cy2 - 4), ctext, font=font(True, 24), fill=BLACK)

    # ---- Sparkline --------------------------------------------------------
    spark = st.get("spark") or []
    sx0, sy0, sx1, sy1 = M, 556, right, 706
    d.text((sx0, sy0 - 26), "Today", font=font(False, 13), fill=GRAY)
    prev = st.get("prevClose")
    pts = [p for p in spark if p is not None]
    if len(pts) >= 2:
        lo, hi = min(pts), max(pts)
        if prev is not None:
            lo, hi = min(lo, prev), max(hi, prev)
        rng = (hi - lo) or 1.0

        def py(v):
            return sy1 - (v - lo) / rng * (sy1 - sy0)

        # baseline (previous close), dashed
        if prev is not None:
            by = py(prev)
            x = sx0
            while x < sx1:
                d.line([(x, by), (min(x + 7, sx1), by)], fill=HAIR, width=1)
                x += 13
            d.text((sx1 - text_w(d, "prev", font(False, 11)), by - 15), "prev", font=font(False, 11), fill=GRAY)
        # polyline
        n = len(pts)
        coords = [(sx0 + i / (n - 1) * (sx1 - sx0), py(v)) for i, v in enumerate(pts)]
        d.line(coords, fill=BLACK, width=2, joint="curve")
        # end dot
        ex, ey = coords[-1]
        d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=BLACK)
    else:
        d.text((sx0, (sy0 + sy1) / 2 - 10), "intraday chart unavailable", font=font(False, 14), fill=GRAY)

    # ---- Footer -----------------------------------------------------------
    d.line([(M, 744), (right, 744)], fill=HAIR, width=1)
    src = st.get("source", "Yahoo Finance")
    foot = "Updated " + now + "  \u00b7  delayed quote  \u00b7  " + src
    d.text((M, 760), foot, font=font(False, 13), fill=GRAY)

    img.save(out)
    return out


def demo_data():
    base = 1689.30
    import random
    random.seed(7)
    spark, v = [], base
    for _ in range(78):
        v += random.uniform(-9, 11)
        spark.append(round(v, 2))
    spark[-1] = 1817.90
    return {
        "time": "00:44",
        "voucher": {"running": False, "hint": "tap the Voucher Queue book"},
        "stock": {
            "name": "Symbiotec Pharmalab Ltd",
            "ticker_label": "NSE : SYMBIOTEC",
            "price": 1817.90, "prevClose": base,
            "change": 128.60, "pct": 7.61,
            "currency": "INR", "spark": spark, "source": "Yahoo Finance",
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--data", help="JSON file or - for stdin")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()

    if a.demo:
        data = demo_data()
    elif a.live:
        from stock import fetch  # on-device sibling module
        data = fetch()
    elif a.data:
        src = sys.stdin if a.data == "-" else open(a.data)
        data = json.load(src)
    else:
        data = demo_data()

    render(data, a.width, a.height, a.out)
    print(a.out)


if __name__ == "__main__":
    main()
