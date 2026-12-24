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

# Front light: the power button toggles between off and FL_ON (0-24).
FL_ON=${FL_ON:-12}

# Hit-boxes - MUST match apps/home_screen.py (TOP0=170, CH=96, GAP=20).
P1="46 170 554 266"
P2="46 286 554 382"
P3="46 402 554 498"
P4="46 518 554 614"
P5="46 634 554 730"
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
    -W A2 "$(date +%H:%M)" >/dev/null 2>&1
}
# Minute resolution on the launcher: refresh once a minute (aligned to the
# minute boundary), not every second - no point ticking seconds here, and it
# lets the device idle far more between updates.
clock_loop() {
  while true; do
    clock_tick
    # busybox ash has no 10# radix; strip one leading zero so 08/09 are not
    # read as octal, then sleep to the next minute boundary.
    s=$(date +%S); s=${s#0}
    sleep $(( 60 - ${s:-0} ))
  done
}

CLOCKPID=""
start_clock() { clock_loop & CLOCKPID=$!; }
stop_clock() { [ -n "$CLOCKPID" ] && kill "$CLOCKPID" 2>/dev/null; CLOCKPID=""; }

stop_pages() {
  pkill -f panel-voucher.sh 2>/dev/null
  pkill -f page2-stopwatch.sh 2>/dev/null
  pkill -f page-matrix.sh 2>/dev/null
  pkill -f page-life.sh 2>/dev/null
  pkill -f page-photo.sh 2>/dev/null
  # Kill the chroot animators too (the base scripts spawn these).
  pkill -f matrix.py 2>/dev/null
  pkill -f life.py 2>/dev/null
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

toggle_light() {  # power button: flip front light between off and FL_ON
  cur=$(lipc-get-prop com.lab126.powerd flIntensity 2>/dev/null)
  case "$cur" in ''|*[!0-9]*) cur=0 ;; esac
  if [ "$cur" -gt 0 ]; then new=0; else new=$FL_ON; fi
  lipc-set-prop com.lab126.powerd flIntensity "$new" >/dev/null 2>&1
  echo "$new" > /sys/class/backlight/bl/brightness 2>/dev/null
}

cleanup() {
  stop_clock
  stop_pages
  kill "$TRPID" "$PWRPID" 2>/dev/null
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

# Power-key watcher writes "POWER" into the same FIFO (chroot python).
chroot "$CHROOT" /bin/sh -c \
  "cd /root/panel/apps && python3 power_read.py > /root/panel/taps.fifo" &
PWRPID=$!

enter_home

exec 3< "$FIFO"
while read -r x y <&3; do
  if [ "$x" = "POWER" ]; then
    toggle_light
    continue
  fi
  case "$x" in ''|*[!0-9]*) continue ;; esac
  case "$y" in ''|*[!0-9]*) continue ;; esac
  if [ "$STATE" = "home" ]; then
    if inbox "$x" "$y" $P1; then
      enter_page panel-voucher.sh
    elif inbox "$x" "$y" $P2; then
      enter_page page2-stopwatch.sh
    elif inbox "$x" "$y" $P3; then
      enter_page page-matrix.sh
    elif inbox "$x" "$y" $P4; then
      enter_page page-photo.sh
    elif inbox "$x" "$y" $P5; then
      enter_page page-life.sh
    fi
  else
    if inbox "$x" "$y" $HZ; then
      enter_home
    fi
  fi
done
