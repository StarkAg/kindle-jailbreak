#!/bin/sh
# Build shell-over-USB: swap gadget to CDC-ethernet, serve DHCP, start telnetd.
# Reversible: reboot restores normal USB mass-storage.
LOG=/mnt/us/usbnet.log
KIP=192.168.15.244
MASK=255.255.255.0
MODDIR=/lib/modules/4.1.15-lab126/kernel/drivers/usb/gadget
exec >"$LOG" 2>&1

echo "=== $(date) usbnet bringup ==="
echo "-- module tools --"
for t in modprobe insmod rmmod lsmod; do printf "%s: " "$t"; (command -v "$t" || echo none); done

echo "-- dropping mass_storage, loading g_ether --"
if command -v modprobe >/dev/null 2>&1; then
  modprobe -r g_mass_storage
  sleep 1
  modprobe g_ether
else
  (command -v rmmod >/dev/null 2>&1 && rmmod g_mass_storage) || /sbin/rmmod g_mass_storage
  sleep 1
  (command -v insmod >/dev/null 2>&1 && insmod "$MODDIR/legacy/g_ether.ko") || /sbin/insmod "$MODDIR/legacy/g_ether.ko"
fi
sleep 2

echo "-- interfaces after load --"
ifconfig -a
USBIF=$(ifconfig -a 2>/dev/null | sed -n 's/^\(usb[0-9][0-9]*\).*/\1/p' | head -1)
[ -z "$USBIF" ] && USBIF=usb0
echo "using iface: $USBIF"
ifconfig "$USBIF" "$KIP" netmask "$MASK" up
ifconfig "$USBIF"

echo "-- dhcp server (so Mac auto-configures) --"
mkdir -p /var/lib/misc
: > /var/lib/misc/udhcpd.leases
cat > /mnt/us/udhcpd.conf <<EOF
start 192.168.15.200
end 192.168.15.210
interface $USBIF
option subnet 255.255.255.0
option lease 86400
max_leases 10
lease_file /var/lib/misc/udhcpd.leases
EOF
killall udhcpd 2>/dev/null
udhcpd -S /mnt/us/udhcpd.conf
sleep 1

echo "-- telnetd, bound to USB only (not wlan0) --"
killall telnetd 2>/dev/null
telnetd -l /bin/sh -b "${KIP}:23"
sleep 1
echo "-- listeners --"
netstat -ltn 2>/dev/null | grep -E ':23|:67' || echo "(netstat shows nothing on 23/67)"
ps 2>/dev/null | grep -E 'telnetd|udhcpd' | grep -v grep
echo DONE
sync

FB=/mnt/us/libkh/bin/fbink
"$FB" -y 8  "USB-ETHERNET UP" 2>/dev/null
"$FB" -y 10 "Kindle: ${KIP}  telnetd :23" 2>/dev/null
"$FB" -y 12 "On Mac: telnet ${KIP}" 2>/dev/null
"$FB" -y 14 "(do NOT reopen USB drive mode)" 2>/dev/null
