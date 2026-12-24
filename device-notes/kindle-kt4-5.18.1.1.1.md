# Kindle KT4 — root shell over USB (self-built)

Firmware 5.18.1.1.1, kernel 4.1.15, armv7l, BusyBox 1.34.1. Jailbreak: SpringBreak jb.sh 2.7.0.
Scriptlets run as **root**. No dropbear/ssh in firmware — we use BusyBox **telnetd** over a
USB-ethernet gadget (`g_ether`). Cleartext, but bound to the USB link only.

## Network scheme
- Kindle USB iface `usb0` = **192.168.15.244**
- Mac gadget iface (e.g. `en7`, "RNDIS/Ethernet Gadget") = **192.168.15.200** (via Kindle's udhcpd)
- telnetd listens on **192.168.15.244:23**, USB only (not wlan0)

## Bring it up (after every reboot — the gadget swap is NOT persistent)
1. Plug USB. Kindle enters USB drive mode; it mounts as /Volumes/Kindle on the Mac.
2. Eject the volume from the Mac (`diskutil eject /Volumes/Kindle`). Kindle returns to home screen, cable still attached.
3. On the Kindle home screen, tap **usbnet**. Screen prints "USB-ETHERNET UP".
4. Mac auto-gets 192.168.15.200 on the new interface. Done.
   - Do NOT re-enter USB drive mode after this; that reloads mass-storage.

## Connect
- Clean one-shot command (from this folder):
  `python3 ksh.py 'any shell command'`   (or `./kcmd 'any shell command'`)
- Interactive raw shell:
  `nc 192.168.15.244 23`   then press Enter

## Revert to normal USB drive
- Just **reboot** the Kindle (hold power ~40s), or from the shell:
  `modprobe -r g_ether; modprobe g_mass_storage file=/dev/loop/0 stall=0 removable=1`
  (reboot is the safe path)

## Files on the Kindle
- `/mnt/us/documents/usbnet.sh`  — the bring-up scriptlet (tap to run)
- `/mnt/us/documents/recon.sh`   — system recon (safe to delete)
- `/mnt/us/usbnet.log`           — last bring-up log
- `/mnt/us/libkh/bin/fbink`      — framebuffer printer (installed by jailbreak)

## Notes
- WiFi was ON during setup (wlan0 192.168.29.x). For OTA safety keep WiFi off unless needed.
- Next upgrades possible from here: cross-compile dropbear for real SSH, add a persistent
  init hook so usbnet starts without a tap, run cron jobs, push a dashboard PNG, etc.
