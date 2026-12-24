#!/bin/sh
# Page 2 Stopwatch (Stop).sh - Scriptlet: tap to stop the Page 2 stopwatch.
# Copy into /mnt/us/documents. Runs as root. Leaves the last time on screen.

LINUX=/mnt/us/linux
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink

pkill -f page2-stopwatch.sh 2>/dev/null
sleep 1
"$FBINK" -q -m -M -y 7 -S 2 -f -W GC16 "stopped" 2>/dev/null

exit 0
