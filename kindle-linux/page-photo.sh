#!/bin/sh
# page-photo.sh - Kindle "Photo Art" page. Stages a source photo from
# /mnt/us/linux/photo.{jpg,jpeg,png} into the chroot, Floyd-Steinberg dithers
# it to full-screen 1-bit e-ink art (photo.py), and displays it once with a
# clean GC16 flash. If no photo is present it shows a "send a photo" card.
#
# Still image (no loop): it stays on screen until you tap the top-left corner
# to return to the launcher.

DIR=$(cd "$(dirname "$0")" && pwd)
[ -f "$DIR/config.env" ] && . "$DIR/config.env"

CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"
OUT="$PANEL/photo.png"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink
W=${WIDTH:-600}
H=${HEIGHT:-800}

sh "$DIR/debian-up.sh" >/dev/null 2>&1

# Stage the source image into the chroot (fbink/chroot can't see /mnt/us).
rm -f "$PANEL"/photo-src.*
for ext in jpg jpeg png JPG JPEG PNG; do
  if [ -f "$DIR/photo.$ext" ]; then
    cp "$DIR/photo.$ext" "$PANEL/photo-src.$ext"
    break
  fi
done

chroot "$CHROOT" /bin/sh -c \
  "cd /root/panel/apps && python3 photo.py --src /root/panel/photo-src \
   --out /root/panel/photo.png --width $W --height $H" >/dev/null 2>&1

[ -f "$OUT" ] && "$FBINK" -q -g file="$OUT" -f -W GC16 >/dev/null 2>&1
