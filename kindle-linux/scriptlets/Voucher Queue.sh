#!/bin/sh
# Voucher Queue.sh - Scriptlet: tap this "book" on the Kindle home screen to
# START the voucher queue. Copy it into /mnt/us/documents. Runs as root.
#
# Marks the queue RUNNING, runs the configured Save/Shiv ERP command (if any),
# and starts the designed eink panel (live Symbiotec stock + status).

LINUX=/mnt/us/linux
CHROOT=/var/tmp/debian
STATE="$CHROOT/root/panel/voucher.state"
FBINK=/mnt/us/libkh/bin/fbink
[ -f "$LINUX/config.env" ] && . "$LINUX/config.env"

"$FBINK" -q -k -S 3 -y 6 "Starting Voucher Queue..." 2>/dev/null

# Turn Wi-Fi on now so the first frame has live numbers (runs in background;
# the panel loop also ensures Wi-Fi before each fetch).
[ -f "$LINUX/wifi-up.sh" ] && setsid sh "$LINUX/wifi-up.sh" </dev/null >/dev/null 2>&1 &

# Mark running.
mkdir -p "$(dirname "$STATE")"
{
  echo "running=1"
  echo "since=$(date +%H:%M)"
  echo "hint=${VOUCHER_HINT:-running}"
} > "$STATE"

# Run the ERP voucher-queue command, if one is configured.
if [ -n "$VOUCHER_CMD" ]; then
  setsid sh -c "$VOUCHER_CMD" </dev/null >/dev/null 2>&1 &
fi

# (Re)start the panel loop.
pkill -f panel-voucher.sh 2>/dev/null
setsid sh "$LINUX/panel-voucher.sh" </dev/null >/dev/null 2>&1 &

exit 0
