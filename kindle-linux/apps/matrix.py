#!/usr/bin/env python3
"""matrix.py - "Digital rain" animation for the Kindle e-ink screen.

Runs inside the Debian chroot (has Pillow). Renders black-on-white columns of
falling code to a PNG, one frame at a time, writing each frame atomically and
then poking a sync FIFO so the base-system loop (page-matrix.sh) flushes it to
the panel with fbink's fast A2 waveform. 1-bit black/white by design - that is
all the A2 waveform shows, and it reads as classic matrix rain anyway.

Usage:
  python3 matrix.py --out /root/panel/anim.png --sync /root/panel/anim.fifo
"""
import argparse
import os
import random

from PIL import Image, ImageDraw, ImageFont

CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:.=*+-<>#$%&"
MONO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


def mono_font(size):
    for p in MONO:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/root/panel/anim.png")
    ap.add_argument("--sync", default="")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--size", type=int, default=22)
    a = ap.parse_args()

    f = mono_font(a.size)
    cw = int(f.getlength("0")) + 2      # cell width
    ch = a.size + 4                     # cell height
    cols = a.width // cw
    rows = a.height // ch + 2
    trail = 12                          # chars drawn behind each drop head

    # Per-column drop head (row index) and speed (rows advanced per frame).
    head = [random.randint(-rows, 0) for _ in range(cols)]
    speed = [random.choice((1, 1, 1, 2)) for _ in range(cols)]
    # A stable glyph per cell so a column looks like streaming code, not noise.
    glyph = [[random.choice(CHARS) for _ in range(rows)] for _ in range(cols)]

    sync = open(a.sync, "w") if a.sync else None
    tmp = a.out + ".tmp"

    while True:
        img = Image.new("L", (a.width, a.height), 255)
        d = ImageDraw.Draw(img)
        for c in range(cols):
            h = head[c]
            x = c * cw
            for t in range(trail):
                r = h - t
                if 0 <= r < rows:
                    # occasionally mutate a glyph so the stream shimmers
                    if random.random() < 0.08:
                        glyph[c][r] = random.choice(CHARS)
                    d.text((x, r * ch), glyph[c][r], font=f, fill=0)
            head[c] += speed[c]
            if head[c] - trail > rows:
                head[c] = random.randint(-rows // 2, 0)
                speed[c] = random.choice((1, 1, 1, 2))
        img.save(tmp, "PNG")
        os.replace(tmp, a.out)
        if sync:
            sync.write("F\n")
            sync.flush()


if __name__ == "__main__":
    main()
