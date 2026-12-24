#!/bin/sh
# restore-kindle.sh - Stop the custom home launcher and bring back the normal
# Kindle UI. Also clears the ENABLE flag so the boot takeover won't re-fire.

echo "Stopping custom home..."
rm -f /mnt/base-us/ENABLE_CUSTOMHOME
pkill -f home.sh 2>/dev/null
pkill -f panel-voucher.sh 2>/dev/null
pkill -f page2-stopwatch.sh 2>/dev/null
pkill -f touch_read.py 2>/dev/null
sleep 1

echo "Restarting Kindle UI..."
start pillow >/dev/null 2>&1
start framework >/dev/null 2>&1
echo "Done. The normal Kindle home should return in a few seconds."
