#!/bin/sh
# panel-btc.sh - Live Bitcoin price panel on the eink screen.
# Fetches via python inside the Debian chroot, renders with fbink.
# Usage: panel-btc.sh [interval_seconds]   (default 300)

DIR=$(dirname "$0")
MNT=/var/tmp/debian
FBINK=/mnt/us/libkh/bin/fbink
INTERVAL=${1:-300}

# Ensure the chroot is mounted.
sh "$DIR/debian-up.sh" >/dev/null 2>&1

while true; do
  OUT=$(chroot "$MNT" /usr/bin/python3 /root/panel/btc.py 2>/dev/null)
  L1=$(echo "$OUT" | sed -n 1p)   # e.g. "BTC/USD  $48,613"
  L2=$(echo "$OUT" | sed -n 2p)   # e.g. "src=coinbase at 18:49:09"

  "$FBINK" -k >/dev/null 2>&1               # clear
  "$FBINK" -S 5 -y 3  "$L1" >/dev/null 2>&1 # big price
  "$FBINK" -S 2 -y 14 "$L2" >/dev/null 2>&1 # small source/time
  "$FBINK" -S 2 -y 16 "Debian 12 . python3 . live" >/dev/null 2>&1

  sync; echo 1 > /proc/sys/vm/drop_caches 2>/dev/null
  sleep "$INTERVAL"
done
