#!/bin/sh
# Voucher Queue (Stop).sh - Scriptlet: tap to STOP the voucher queue panel.
# Copy it into /mnt/us/documents alongside "Voucher Queue.sh".

LINUX=/mnt/us/linux
CHROOT=/var/tmp/debian
STATE="$CHROOT/root/panel/voucher.state"
FBINK=/mnt/us/libkh/bin/fbink

# Stop the refresh loop.
pkill -f panel-voucher.sh 2>/dev/null

# Mark idle and render one final frame showing IDLE + last price.
printf 'running=0\n' > "$STATE"
sh "$LINUX/panel-voucher.sh" --once 2>/dev/null

"$FBINK" -q -S 2 -y 22 "Voucher Queue stopped." 2>/dev/null
exit 0
