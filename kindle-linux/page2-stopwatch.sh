#!/bin/sh
# page2-stopwatch.sh - Kindle "Page 2": an e-ink stopwatch that ticks every
# second. The static chrome (header, title, labels, footer) is rendered ONCE
# with Pillow inside the Debian chroot and pushed with `fbink -g`. The elapsed
# time is then painted into a reserved centre band every second with fbink's
# fast A2 waveform - a full PNG re-render at 1 Hz would flash the panel.
#
# Elapsed = now - start, read fresh from the wall clock each tick, so it stays
# accurate even if a tick slips. Start epoch lives in stopwatch.state.
#
# Usage: page2-stopwatch.sh            (loop, ticking every second)
#        page2-stopwatch.sh --chrome   (just (re)draw the static chrome + exit)

DIR=$(cd "$(dirname "$0")" && pwd)
[ -f "$DIR/config.env" ] && . "$DIR/config.env"

CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"
OUT="$PANEL/stopwatch.png"
STATE="$DIR/stopwatch.state"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink

W=${WIDTH:-600}
H=${HEIGHT:-800}
# The big digits are drawn with fbink OpenType (DejaVu, to match the chrome),
# auto-fit into the reserved band. NOTE: fbink OT top/bottom are MARGINS from
# the screen edges, not absolute rows - so bottom margin = H - band_bottom.
# Band occupies absolute y [TOP_MARGIN, H-BOT_MARGIN] = [322, 482].
TTF=${SW_TTF:-/mnt/us/fonts/DejaVuSans-Bold.ttf}
TOP_MARGIN=${SW_TOP_MARGIN:-322}
BOT_MARGIN=${SW_BOT_MARGIN:-318}
FULL_EVERY=${SW_FULL_EVERY:-120}   # full-flash refresh every N ticks (ghost clear)

# Start epoch: reuse if valid, else start now.
START=$(cat "$STATE" 2>/dev/null)
case "$START" in
  ''|*[!0-9]*) START=$(date +%s); echo "$START" > "$STATE" ;;
esac
SINCE=$(date -d "@$START" +%H:%M 2>/dev/null)
[ -n "$SINCE" ] || SINCE=$(date +%H:%M)

draw_chrome() {
  sh "$DIR/debian-up.sh" >/dev/null 2>&1
  chroot "$CHROOT" /bin/sh -c "cd /root/panel/apps && \
    python3 stopwatch_screen.py --since '$SINCE' --width $W --height $H /root/panel/stopwatch.png" \
    >/dev/null 2>&1
  [ -f "$OUT" ] && "$FBINK" -g file="$OUT" >/dev/null 2>&1
}

fmt() {   # seconds -> HH:MM:SS
  s=$1
  printf '%02d:%02d:%02d' $((s/3600)) $(((s%3600)/60)) $((s%60))
}

draw_chrome
[ "$1" = "--chrome" ] && exit 0

i=0
while true; do
  now=$(date +%s)
  el=$((now - START))
  [ "$el" -lt 0 ] && el=0
  t=$(fmt "$el")
  if [ $((i % FULL_EVERY)) -eq 0 ]; then
    # Occasional clean flash to clear A2 ghosting.
    "$FBINK" -q -t regular="$TTF",top="$TOP_MARGIN",bottom="$BOT_MARGIN",size=0 \
      -m -f -W GC16 "$t" >/dev/null 2>&1
  else
    "$FBINK" -q -t regular="$TTF",top="$TOP_MARGIN",bottom="$BOT_MARGIN",size=0 \
      -m -W A2 "$t" >/dev/null 2>&1
  fi
  i=$((i + 1))
  sleep 1
done
