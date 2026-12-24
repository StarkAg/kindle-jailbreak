#!/usr/bin/env python3
"""photo.py - Turn a photo into full-screen dithered e-ink artwork.

Runs inside the Debian chroot. Loads a source image (staged by page-photo.sh
into the panel dir), fits it to the panel, boosts contrast, and Floyd-Steinberg
dithers it to crisp 1-bit black/white that looks great on e-ink. One-shot: it
writes a single PNG and exits; the base script displays it with a clean GC16
flash. If no source image is present, it draws a "send a photo" placeholder.

Usage:
  python3 photo.py --src /root/panel/photo-src --out /root/panel/photo.png
(--src is a basename; any .jpg/.jpeg/.png next to it is used.)
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    p = os.path.join(FONT_DIR, name)
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def find_src(base):
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
        if os.path.exists(base + ext):
            return base + ext
    if os.path.exists(base):
        return base
    return None


def placeholder(w, h, out):
    img = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(img)
    d.text((46, 120), "Photo Art", font=font(True, 56), fill=0)
    lines = [
        "No photo loaded yet.",
        "",
        "Copy a picture to the Kindle at:",
        "  /mnt/us/linux/photo.jpg",
        "(.jpg, .jpeg or .png)",
        "",
        "then open this page again and it",
        "becomes full-screen dithered art.",
    ]
    y = 230
    for ln in lines:
        d.text((46, y), ln, font=font(False, 24), fill=60)
        y += 44
    img.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/root/panel/photo-src")
    ap.add_argument("--out", default="/root/panel/photo.png")
    ap.add_argument("--width", type=int, default=600)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()

    src = find_src(a.src)
    if not src:
        placeholder(a.width, a.height, a.out)
        return

    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("L")
    im = ImageOps.autocontrast(im, cutoff=1)
    # Fit inside the panel, centered on white.
    im.thumbnail((a.width, a.height), Image.LANCZOS)
    canvas = Image.new("L", (a.width, a.height), 255)
    canvas.paste(im, ((a.width - im.width) // 2, (a.height - im.height) // 2))
    # Floyd-Steinberg dither to 1-bit, then back to L for a plain grayscale PNG.
    canvas.convert("1").convert("L").save(a.out)


if __name__ == "__main__":
    main()
