#!/bin/sh
# page-life.sh - Kindle "Game of Life" page. A chroot Python process evolves a
# Conway grid and renders each generation to a PNG; this base loop flushes new
# generations to the panel with fbink's fast A2 waveform, synced over a FIFO.
# A periodic GC16 flash clears A2 ghosting.
#
# Full-bleed animation (no header): tap the top-left corner to return home.

DIR=$(cd "$(dirname "$0")" && pwd)
[ -f "$DIR/config.env" ] && . "$DIR/config.env"

CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"
FIFO="$PANEL/anim.fifo"
OUT="$PANEL/anim.png"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink
W=${WIDTH:-600}
H=${HEIGHT:-800}
FULL_EVERY=${ANIM_FULL_EVERY:-60}

sh "$DIR/debian-up.sh" >/dev/null 2>&1
pkill -f matrix.py 2>/dev/null; pkill -f life.py 2>/dev/null
rm -f "$FIFO"; mkfifo "$FIFO" 2>/dev/null
"$FBINK" -q -k >/dev/null 2>&1

chroot "$CHROOT" /bin/sh -c \
  "cd /root/panel/apps && python3 life.py --out /root/panel/anim.png \
   --sync /root/panel/anim.fifo --width $W --height $H" &
APID=$!

cleanup() { kill "$APID" 2>/dev/null; pkill -f life.py 2>/dev/null; rm -f "$FIFO"; }
trap cleanup INT TERM EXIT

i=0
exec 3< "$FIFO"
while read -r _ <&3; do
  [ -f "$OUT" ] || continue
  if [ $((i % FULL_EVERY)) -eq 0 ]; then
    "$FBINK" -q -g file="$OUT" -f -W GC16 >/dev/null 2>&1
  else
    "$FBINK" -q -g file="$OUT" -W A2 >/dev/null 2>&1
  fi
  i=$((i + 1))
done
