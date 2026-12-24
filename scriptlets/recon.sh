#!/bin/sh
# One-tap recon: discover what this Kindle has for building shell-over-USB.
OUT=/mnt/us/usbnet-recon.txt
{
echo "=== date ==="; date
echo "=== id / whoami ==="; id; whoami 2>/dev/null
echo "=== uname ==="; uname -a
echo "=== version ==="; cat /etc/prettyversion.txt 2>/dev/null; cat /etc/version* 2>/dev/null
echo "=== busybox applets ==="; busybox 2>&1 | sed -n '1,60p'
echo "=== daemons on PATH ==="; for b in dropbear dropbearkey dbclient telnetd sshd ssh inetd socat nc ncat; do printf "%s: " "$b"; (command -v "$b" 2>/dev/null || echo NO); done
echo "=== daemon binaries on disk ==="; ls -la /usr/sbin/dropbear* /usr/sbin/telnetd /usr/bin/telnetd /sbin/telnetd /usr/bin/dbclient 2>/dev/null
echo "=== net ifaces ==="; (ifconfig -a 2>/dev/null || ip addr 2>/dev/null)
echo "=== UDC (usb device controllers) ==="; ls -la /sys/class/udc/ 2>/dev/null
echo "=== loaded gadget modules ==="; lsmod 2>/dev/null | grep -iE 'g_ether|usb_f|libcomposite|g_mass|g_multi|g_serial|arcotg|musb'
echo "=== configfs usb_gadget ==="; ls -laR /sys/kernel/config/usb_gadget/ 2>/dev/null | sed -n '1,40p'
echo "=== gadget modules available ==="; find /lib/modules -type f \( -name 'g_ether*' -o -name 'usb_f_*' -o -name 'libcomposite*' -o -name 'g_mass*' -o -name 'g_multi*' \) 2>/dev/null
echo "=== how usb/mass-storage is driven now ==="; grep -iE 'vfat|gadget|mass' /proc/mounts 2>/dev/null; ps 2>/dev/null | grep -iE 'mass_storage|g_ether|usb|mtp' | grep -v grep
echo "=== existing usbnet bits ==="; ls -la /mnt/us/usbnet* 2>/dev/null; ls /etc/init.d 2>/dev/null | sed -n '1,50p'
echo "=== lipc tools ==="; command -v lipc-set-prop 2>/dev/null; command -v lipc-get-prop 2>/dev/null
echo "=== scriptlets present ==="; ls -la /mnt/us/documents/*.sh 2>/dev/null
echo "DONE"
} > "$OUT" 2>&1
sync
/mnt/us/libkh/bin/fbink -y 10 "Recon complete. usbnet-recon.txt written." 2>/dev/null
/mnt/us/libkh/bin/fbink -y 12 "Replug USB and tell Claude." 2>/dev/null
