#!/bin/sh
# debian-down.sh - Unmount binds + image, detach loop. Leaves the image file.
MNT=/var/tmp/debian
LOOP=/dev/loop/20

for d in dev/pts dev sys proc; do
  mountpoint -q "$MNT/$d" && umount "$MNT/$d"
done
mountpoint -q "$MNT" && umount "$MNT"
losetup -d "$LOOP" 2>/dev/null

echo "Debian down."
