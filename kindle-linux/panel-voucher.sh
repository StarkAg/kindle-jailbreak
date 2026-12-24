#!/bin/sh
# panel-voucher.sh - render the Voucher Queue + stock screen to the eink panel,
# refreshing on a timer. Fetch + render happen inside the Debian chroot; the
# resulting PNG is pushed to the framebuffer with fbink.
#
# Usage: panel-voucher.sh            (loops forever)
#        panel-voucher.sh --once     (render a single frame and exit)

DIR=$(cd "$(dirname "$0")" && pwd)
[ -f "$DIR/config.env" ] && . "$DIR/config.env"
INTERVAL=${INTERVAL:-60}

CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"
OUT="$PANEL/out.png"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink

# Bring the chroot up if needed.
sh "$DIR/debian-up.sh" >/dev/null 2>&1

# Visible panel size. NOTE: /sys/.../virtual_size reports the virtual fb
# (e.g. 600x10752 with all page-flip buffers) which is NOT what we want.
# The KT4 visible panel is 600x800; override in config.env if needed.
W=${WIDTH:-600}
H=${HEIGHT:-800}

render_once() {
  # Make sure Wi-Fi is up so the live fetch can reach Yahoo.
  sh "$DIR/wifi-up.sh" >/dev/null 2>&1
  chroot "$CHROOT" /bin/sh -c "cd /root/panel/apps && \
    VQ_SYMBOL='$VQ_SYMBOL' VQ_NAME='$VQ_NAME' VQ_TICKER='$VQ_TICKER' \
    python3 voucher_screen.py --live --width $W --height $H /root/panel/out.png" \
    >/dev/null 2>&1
  [ -f "$OUT" ] && "$FBINK" -g file="$OUT" >/dev/null 2>&1
  sync; echo 1 > /proc/sys/vm/drop_caches 2>/dev/null
}

if [ "$1" = "--once" ]; then
  render_once
  exit 0
fi

while true; do
  render_once
  sleep "$INTERVAL"
done
