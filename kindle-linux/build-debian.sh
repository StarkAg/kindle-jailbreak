#!/bin/sh
# build-debian.sh - Build a Debian 12 (bookworm) armhf userland in an ext4
# image file on the Kindle, loop-mountable and entered via chroot.
#
# Runs on-device as root (Scriptlet or USB root shell). Non-destructive:
# creates ONE image file, touches nothing in the lab126 rootfs.
#
# Memory-safety notes (KT4, 512MB RAM, eink):
#   - The image lives on /mnt/base-us (raw kernel vfat, NO FUSE) because large
#     writes through the fsp FUSE layer on /mnt/us exhaust RAM and the writer
#     process gets killed mid-dd.
#   - dd is chunked (conv=notrunc) and a background flusher runs sync +
#     drop_caches every few seconds so the page cache never balloons.
#   - FAT caps a single file at 4GB; keep IMG_MB well under that.

set -e

IMG=/mnt/base-us/debian.img
IMG_MB=1536                 # 1.5 GB
CHUNK_MB=32
ROOTFS_URL="https://images.linuxcontainers.org/images/debian/bookworm/armhf/default/20261224_05:55/rootfs.tar.xz"
ROOTFS_SHA256="a22c23618adcede113a8a15a76b6a6a22971a0bf1de6f22346a734729806241b"
MNT=/var/tmp/debian
LOOP=/dev/loop/20

echo "[*] free RAM before:"; grep MemFree /proc/meminfo

# Background flusher keeps RAM from filling during the big writes.
( while true; do sync; echo 1 > /proc/sys/vm/drop_caches 2>/dev/null; sleep 4; done ) &
FLUSHER=$!
trap 'kill $FLUSHER 2>/dev/null' EXIT

# 1. Allocate the image in chunks (notrunc so each chunk appends).
echo "[*] allocating ${IMG_MB}MB image at $IMG (chunked)"
rm -f "$IMG"
n=$(( IMG_MB / CHUNK_MB ))
i=0
while [ $i -lt $n ]; do
  dd if=/dev/zero of="$IMG" bs=1M count=$CHUNK_MB seek=$(( i * CHUNK_MB )) conv=notrunc 2>/dev/null
  i=$(( i + 1 ))
done

# 2. Format ext4 and loop-mount.
echo "[*] mkfs.ext4"
[ -e "$LOOP" ] || mknod "$LOOP" b 7 20
losetup "$LOOP" "$IMG"
mke2fs -t ext4 -F -m 0 "$LOOP"
mkdir -p "$MNT"
mount -t ext4 "$LOOP" "$MNT"

# 3. Fetch + verify the Debian rootfs tarball.
echo "[*] downloading rootfs"
TARBALL=/mnt/base-us/rootfs.tar.xz
curl -L -o "$TARBALL" "$ROOTFS_URL"
echo "$ROOTFS_SHA256  $TARBALL" | sha256sum -c -

# 4. Extract into the image.
echo "[*] extracting"
xz -dc "$TARBALL" | tar -x -C "$MNT"
rm -f "$TARBALL"

sync
echo "[*] done. rootfs installed at $MNT"
echo "[*] now run debian-up.sh / enter.sh to use it."
