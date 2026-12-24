#!/usr/bin/env python3
"""life.py - Conway's Game of Life on the Kindle e-ink screen.

Runs inside the Debian chroot. Evolves a low-res grid (fast, pure Python),
renders it as crisp black blocks scaled up to the full panel, and syncs each
generation to the base-system fbink loop (page-life.sh) over a FIFO. Reseeds
automatically when the population dies out or the pattern gets stuck.

Usage:
  python3 life.py --out /root/panel/anim.png --sync /root/panel/anim.fifo
"""
import argparse
import os
import random

from PIL import Image

GW, GH = 75, 100          # grid cells (600x800 / 8px blocks)


def seed(n):
    return bytearray(1 if random.random() < 0.28 else 0 for _ in range(n))


def step(cur, w, h):
    nxt = bytearray(w * h)
    for y in range(h):
        yu = ((y - 1) % h) * w
        yd = ((y + 1) % h) * w
        yc = y * w
        for x in range(w):
            xl = (x - 1) % w
            xr = (x + 1) % w
            n = (cur[yu + xl] + cur[yu + x] + cur[yu + xr] +
                 cur[yc + xl] + cur[yc + xr] +
                 cur[yd + xl] + cur[yd + x] + cur[yd + xr])
            if cur[yc + x]:
                nxt[yc + x] = 1 if (n == 2 or n == 3) else 0
            else:
                nxt[yc + x] = 1 if n == 3 else 0
    return nxt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/root/panel/anim.png")
    ap.add_argument("--sync", default="")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()

    cur = seed(GW * GH)
    sync = open(a.sync, "w") if a.sync else None
    tmp = a.out + ".tmp"
    recent = []
    gens = 0

    while True:
        # Render: live cell -> black (0), dead -> white (255); scale up as blocks.
        buf = bytes(0 if v else 255 for v in cur)
        img = Image.frombytes("L", (GW, GH), buf).resize(
            (a.width, a.height), Image.NEAREST)
        img.save(tmp, "PNG")
        os.replace(tmp, a.out)
        if sync:
            sync.write("F\n")
            sync.flush()

        cur = step(cur, GW, GH)
        gens += 1
        pop = sum(cur)
        h = hash(bytes(cur))
        recent.append(h)
        if len(recent) > 6:
            recent.pop(0)
        # Reseed if extinct, stuck in a short cycle, or very long-lived.
        if pop < 8 or recent.count(h) > 2 or gens > 400:
            cur = seed(GW * GH)
            recent = []
            gens = 0


if __name__ == "__main__":
    main()
