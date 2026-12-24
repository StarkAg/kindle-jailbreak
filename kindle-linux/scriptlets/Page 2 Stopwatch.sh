#!/bin/sh
# Page 2 Stopwatch.sh - Scriptlet: tap this "book" on the Kindle home screen to
# start PAGE 2, the e-ink stopwatch. Copy into /mnt/us/documents. Runs as root.
#
# Resets the timer to now and starts the ticking display (updates every second).
# Also stops Page 1 (voucher panel) so the two don't fight over the screen.

LINUX=/mnt/us/linux
STATE="$LINUX/stopwatch.state"
FBINK=/mnt/us/libkh/bin/fbink
[ -x "$FBINK" ] || FBINK=fbink

"$FBINK" -q -k -S 3 -y 6 "Starting Stopwatch..." 2>/dev/null

# Stop whatever is currently driving the panel.
pkill -f panel-voucher.sh 2>/dev/null
pkill -f page2-stopwatch.sh 2>/dev/null

# Reset the stopwatch to zero (start = now).
date +%s > "$STATE"

# Launch the ticking loop detached.
setsid sh "$LINUX/page2-stopwatch.sh" </dev/null >/dev/null 2>&1 &

exit 0
