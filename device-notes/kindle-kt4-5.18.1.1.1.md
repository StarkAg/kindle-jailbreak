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

## Foundation install (2026-12-24, via USB root shell)
KPM is **pre-installed by SpringBreak** at `/var/local/kmc/` — not under /mnt/us.
- Binary: `/var/local/kmc/bin/kpm` (v0.2.4). The `;kpm ...` search-bar command is just
  `/var/local/kmc/sbin/kpm.sh` → `su -c "kpm --fbink $*"`. So KPM can be driven **entirely
  from the root shell, no device tapping**: `/var/local/kmc/bin/kpm -y install <pkg>`.
- Repo already configured: `kindlemodding` → https://repo.kindlemodding.org/manifest.v2.json
- Large installs (koreader ~41MB) outlive a telnet drop only if detached:
  `setsid sh -c '.../kpm -y install koreader > /mnt/us/ko_install.log 2>&1' </dev/null &`
  then poll the log. A plain foreground run dies when ksh.py's 25s window closes.

Installed & verified:
- **Jobman 1.3.1** — `/mnt/us/jobman/` + home-screen scriptlet `/mnt/us/documents/jobman.sh`.
- **KOReader v2026.07.1** (pkg 2026.7.2) — `/mnt/us/koreader/` (88.7M) + `/mnt/us/documents/KOReader.sh`.
  (Bundles its own `dropbear` — a path to real SSH later, per Phase 5.)

## OTA blocking — ALREADY DONE by the jailbreak
`/usr/bin/otaupd` and `/usr/bin/otav3` do **not exist**; jb renamed them to `.bck`
(dated May 21 2026). The otaupd/otav3 upstart jobs reference missing binaries, so OTA
cannot run. Jobman's "Disable OTA Updates" does exactly this rename (+ `chattr +i` on the
.bck). `chattr +i` here fails — `/usr` is a **read-only** fs — which is itself extra
protection and unnecessary since the active binaries are already gone.
- To RE-ENABLE OTA (don't, normally): `mv otaupd.bck otaupd; mv otav3.bck otav3` + reboot
  (Jobman's enable path; it reboots).
- Net effect: even with Wi-Fi ON, there is no OTA binary to pull a re-patch. Wi-Fi-off is
  now belt-and-suspenders, not load-bearing.

## Launching
Tap the "book" on the Kindle home screen (KOReader / Jobman / usbnet), or from shell:
`/var/local/kmc/bin/kpm launch koreader`. The **Kindle home screen stays** — KOReader and
Jobman are apps layered on top of stock firmware, not a replacement OS. Exiting KOReader
returns to the Kindle home.

## Custom Linux — Debian armhf chroot (2026-12-25)

Built and PROVEN: a real Debian 12 (bookworm) armhf userland in a loop-mounted
ext4 image, entered via chroot on top of the lab126 kernel. Scripts committed
to the repo under `kindle-linux/`; copies live on-device in `/mnt/us/linux/`.

- **Image:** `/mnt/base-us/debian.img`, 1.5 GB, ext4. On `/mnt/base-us` (raw
  kernel vfat) NOT `/mnt/us` (fsp FUSE) — FUSE writes exhaust RAM and kill the
  writer. dd chunked + background `sync`/`drop_caches` flusher during build.
- **Loop node:** `/dev/loop/20` (subdir style; 0–11 taken; `mknod ... b 7 20`).
- **Rootfs:** linuxcontainers debian/bookworm/armhf default, SHA-256 verified.
- **Bring-up (re-run after every reboot):** `debian-up.sh` losetup + mount +
  bind /proc,/sys,/dev,/dev/pts + resolv.conf 8.8.8.8. `enter.sh` → chroot bash.
- **Verified:** `apt update` (hit deb.debian.org, fetched 693 kB); installed
  python3 3.11.2 + python3-requests; live BTC fetch from Coinbase; `fbink`
  rendered price to eink; teardown→remount cycle recovered and app still ran.
- **App pattern:** poll in chroot → print lines → `fbink -S <N> -y <row>` on a
  timer. Template: `panel-btc.sh` + `apps/btc.py`. fbink has NO screenshot;
  view on device. `-S` takes a separate token (`-S 5`), not `-S5`.
- **Reversible:** `debian-down.sh` then `rm /mnt/base-us/debian.img` → device
  exactly as before. Firmware never touched; not a brick risk. No slowdown —
  Kindle UI untouched, apps use CPU/RAM only while running.
- **Not possible:** wiping firmware / replacing the kernel = permanent brick
  (signed+locked bootloader, no mainline EPDC/Wi-Fi/touch drivers). Chroot is
  the only safe path to a custom userland.

## Notes
- WiFi was ON during setup (wlan0 192.168.29.x). OTA is binary-blocked so this is safe now.
- Next upgrades possible from here: cross-compile dropbear for real SSH, add a persistent
  init hook so usbnet starts without a tap, run cron jobs, push a dashboard PNG, etc.
- Possible next: auto-start the Debian panel on boot / suppress the Amazon UI (needs owner OK).
