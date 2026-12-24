#!/bin/sh
# debian-up.sh - Mount the Debian image and bind the kernel filesystems.
# Idempotent: safe to run after a reboot (which tears everything down).
set -e

IMG=/mnt/base-us/debian.img
MNT=/var/tmp/debian
LOOP=/dev/loop/20

[ -e "$LOOP" ] || mknod "$LOOP" b 7 20
losetup "$LOOP" 2>/dev/null | grep -q "$IMG" || losetup "$LOOP" "$IMG"

mkdir -p "$MNT"
mountpoint -q "$MNT" || mount -t ext4 "$LOOP" "$MNT"

for d in proc sys dev dev/pts; do
  mkdir -p "$MNT/$d"
  mountpoint -q "$MNT/$d" || mount --bind "/$d" "$MNT/$d"
done

# DNS for apt / https inside the chroot.
echo "nameserver 8.8.8.8" > "$MNT/etc/resolv.conf"

echo "Debian up. Enter with: chroot $MNT /bin/bash -l"
