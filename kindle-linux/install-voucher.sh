#!/bin/sh
# install-voucher.sh - one-time setup for the Voucher Queue + stock panel.
# Copies the app + fonts into the Debian chroot and installs Python deps.
# Needs Wi-Fi ON for the apt step (turn it off again afterwards).
set -e

DIR=$(cd "$(dirname "$0")" && pwd)
CHROOT=/var/tmp/debian
PANEL="$CHROOT/root/panel"

sh "$DIR/debian-up.sh"

echo "[*] installing python deps + fonts in chroot (needs Wi-Fi)"
chroot "$CHROOT" /bin/sh -c "apt-get update && apt-get install -y --no-install-recommends python3 python3-pil python3-requests ca-certificates fonts-dejavu-core"

echo "[*] copying app into $PANEL"
mkdir -p "$PANEL/apps" "$PANEL/fonts"
cp "$DIR/apps/"*.py "$PANEL/apps/"
# Bundled fonts are optional: if present they are used, else the system
# fonts-dejavu-core installed above is used.
cp "$DIR/fonts/"*.ttf "$PANEL/fonts/" 2>/dev/null || true
# seed idle state
printf 'running=0\n' > "$PANEL/voucher.state"

echo "[*] done. Start it with: sh $DIR/panel-voucher.sh"
echo "    or copy the scriptlets into /mnt/us/documents and tap 'Voucher Queue'."
