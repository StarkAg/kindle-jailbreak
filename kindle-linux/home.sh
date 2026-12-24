#!/bin/sh
# home.sh - Custom Kindle HOME / launcher. Takes over the screen (stops the
# stock framework UI), shows a launcher with two tap-cards, and routes touches:
#   - tap "Voucher Queue" card  -> Page 1 (panel-voucher.sh)
#   - tap "Stopwatch" card      -> Page 2 (page2-stopwatch.sh)
#   - tap the top-left "< SHIV ERP" header -> back to the launcher
# A live HH:MM:SS clock ticks in the header (fbink partial refresh) while on
# the launcher. Touch comes from touch_read.py (chroot); taps arrive over a
# FIFO so this dispatch loop runs in the main shell and keeps its state.
#
# Restore the normal Kindle UI any time with: restore-kindle.sh
# Kill-switch: create /mnt/base-us/DISABLE_CUSTOMHOME (then reboot) to stop the
# boot takeover; home.sh also exits immediately if that file exists.

DIR=$(cd "$(dirname "$0")" && pwd)
[ -f "$DIR/config.env" ] && . "$DIR/config.env"

CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"
FIFO="$PANEL/taps.fifo"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink
TTF=${SW_TTF:-/mnt/us/fonts/DejaVuSans-Bold.ttf}
W=${WIDTH:-600}
H=${HEIGHT:-800}

# Touch orientation (calibrated once; overridable in config.env).
TOUCH_FLIP_X=${TOUCH_FLIP_X:-0}
TOUCH_FLIP_Y=${TOUCH_FLIP_Y:-0}
TOUCH_SWAP=${TOUCH_SWAP:-0}

# Hit-boxes - MUST match apps/home_screen.py (x0 y0 x1 y1).
P1="46 250 554 452"
P2="46 486 554 688"
# Top-left zone = back to launcher while inside a page.
HZ="0 0 170 100"

# Bail out if the kill-switch is present.
[ -e /mnt/base-us/DISABLE_CUSTOMHOME ] && exit 0

inbox() {  # x y  x0 y0 x1 y1
  [ "$1" -ge "$3" ] && [ "$1" -le "$5" ] && [ "$2" -ge "$4" ] && [ "$2" -le "$6" ]
}

take_over() {
  stop framework >/dev/null 2>&1
  stop pillow >/dev/null 2>&1
  # Front light off, but the screen stays on (e-ink holds + partial refresh).
  lipc-set-prop com.lab126.powerd flIntensity 0 >/dev/null 2>&1
  echo 0 > /sys/class/backlight/bl/brightness 2>/dev/null
  sh "$DIR/debian-up.sh" >/dev/null 2>&1
}

show_home() {
  chroot "$CHROOT" /bin/sh -c \
    "cd /root/panel/apps && python3 home_screen.py --width $W --height $H /root/panel/home.png" \
    >/dev/null 2>&1
  [ -f "$PANEL/home.png" ] && "$FBINK" -q -g file="$PANEL/home.png" >/dev/null 2>&1
}

clock_tick() {
  "$FBINK" -q -t regular="$TTF",top=34,bottom=730,left=356,right=40,size=0 \
    -W A2 "$(date +%H:%M:%S)" >/dev/null 2>&1
}
clock_loop() { while true; do clock_tick; sleep 1; done; }

CLOCKPID=""
start_clock() { clock_loop & CLOCKPID=$!; }
stop_clock() { [ -n "$CLOCKPID" ] && kill "$CLOCKPID" 2>/dev/null; CLOCKPID=""; }

stop_pages() {
  pkill -f panel-voucher.sh 2>/dev/null
  pkill -f page2-stopwatch.sh 2>/dev/null
}

enter_home() {
  stop_pages
  show_home
  start_clock
  STATE=home
}

enter_page() {  # $1 = page script
  stop_clock
  stop_pages
  # The page's own full render clears the launcher (and any stale clock) and
  # paints its "< SHIV ERP" header, which is the tap-to-go-home affordance;
  # the top-left HZ hit-box below returns here.
  setsid sh "$DIR/$1" </dev/null >/dev/null 2>&1 &
  STATE=page
}

cleanup() {
  stop_clock
  stop_pages
  kill "$TRPID" 2>/dev/null
  rm -f "$FIFO"
}
trap cleanup INT TERM EXIT

# --- start -------------------------------------------------------------------
take_over
rm -f "$FIFO"; mkfifo "$FIFO" 2>/dev/null

# Touch reader writes "x y" lines into the FIFO (chroot python).
chroot "$CHROOT" /bin/sh -c \
  "cd /root/panel/apps && TOUCH_W=$W TOUCH_H=$H \
   TOUCH_FLIP_X=$TOUCH_FLIP_X TOUCH_FLIP_Y=$TOUCH_FLIP_Y TOUCH_SWAP=$TOUCH_SWAP \
   TOUCH_LOG=/root/panel/taps.log \
   python3 touch_read.py > /root/panel/taps.fifo" &
TRPID=$!

enter_home

exec 3< "$FIFO"
while read -r x y <&3; do
  case "$x" in ''|*[!0-9]*) continue ;; esac
  case "$y" in ''|*[!0-9]*) continue ;; esac
  if [ "$STATE" = "home" ]; then
    if inbox "$x" "$y" $P1; then
      enter_page panel-voucher.sh
    elif inbox "$x" "$y" $P2; then
      enter_page page2-stopwatch.sh
    fi
  else
    if inbox "$x" "$y" $HZ; then
      enter_home
    fi
  fi
done
