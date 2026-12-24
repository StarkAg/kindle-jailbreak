#!/bin/sh
# wifi-up.sh - make sure the Kindle's Wi-Fi is on and associated before we try
# to pull live numbers. Turns wireless on via lipc (the airplane-mode toggle),
# then waits (up to ~25s) for wlan0 to get an IPv4 address. Safe to call often:
# if Wi-Fi is already up it returns almost immediately.
#
# Exit 0 if wlan0 has an IP, 1 otherwise (panel then renders the last data).

has_ip() {
  ip addr show wlan0 2>/dev/null | grep -q 'inet '
}

# Already connected? Done.
has_ip && exit 0

# Turn wireless on (no-op if already enabled). lipc is the Kindle's own IPC;
# this is the same switch the Airplane Mode toggle flips.
if command -v lipc-set-prop >/dev/null 2>&1; then
  lipc-set-prop com.lab126.cmd wirelessEnable 1 >/dev/null 2>&1
  lipc-set-prop com.lab126.wifid enable 1       >/dev/null 2>&1
fi

# Give wifid time to associate and DHCP to finish.
i=0
while [ "$i" -lt 25 ]; do
  has_ip && exit 0
  sleep 1
  i=$((i + 1))
done

exit 1
