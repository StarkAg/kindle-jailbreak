<div align="center">

<img src="./assets/header.svg" alt="Kindle Jailbreak" width="100%" />

<br/>

[![Stars](https://img.shields.io/github/stars/StarkAg/kindle-jailbreak?style=for-the-badge&color=5eead4&labelColor=0b1020&logo=github)](https://github.com/StarkAg/kindle-jailbreak/stargazers)
[![Forks](https://img.shields.io/github/forks/StarkAg/kindle-jailbreak?style=for-the-badge&color=38bdf8&labelColor=0b1020&logo=github)](https://github.com/StarkAg/kindle-jailbreak/network/members)
[![License](https://img.shields.io/badge/License-MIT-a78bfa?style=for-the-badge&labelColor=0b1020)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/StarkAg/kindle-jailbreak?style=for-the-badge&color=f472b6&labelColor=0b1020)](https://github.com/StarkAg/kindle-jailbreak/commits)
[![Website](https://img.shields.io/badge/read_the_guide-starkag.github.io-5eead4?style=for-the-badge&labelColor=0b1020)](https://starkag.github.io/kindle-jailbreak/)

![Device](https://img.shields.io/badge/device-Kindle_10th_gen_(KT4)-5eead4?style=flat-square&labelColor=0b1020)
![Firmware](https://img.shields.io/badge/firmware-5.18.1.1.1-38bdf8?style=flat-square&labelColor=0b1020)
![Arch](https://img.shields.io/badge/arch-armv7l-a78bfa?style=flat-square&labelColor=0b1020)
![Userland](https://img.shields.io/badge/userland-BusyBox_1.34-f472b6?style=flat-square&labelColor=0b1020)
![Jailbreak](https://img.shields.io/badge/jailbreak-SpringBreak-fbbf24?style=flat-square&labelColor=0b1020)
![Userland+](https://img.shields.io/badge/+-Debian_12_armhf-ef4444?style=flat-square&labelColor=0b1020)

### Jailbreak a Kindle you own, open a root shell over the plain USB cable, and run a real Debian 12 Linux on it — no SSH package, no cloud, no brick.

<img src="./assets/demo.svg" alt="Root shell over USB demo" width="86%" />

</div>

---

## What this is

A compact, reproducible toolkit and field guide that takes a **Kindle e-reader you own** all the way
from stock firmware to a **real Debian 12 Linux machine** that runs your own apps on the e-ink screen.
The full flow is four stages:

1. **Jailbreak** with SpringBreak (modern, no ad-supported device required).
2. **Root shell over the USB cable** — there is no SSH daemon in Kindle firmware, so this repo builds
   its own: it flips the USB gadget from mass-storage to **USB-ethernet** (`g_ether`), runs a tiny
   **DHCP** server so the host auto-configures, and starts **`telnetd` bound to the USB link only**.
3. **Foundation** — install **KPM** (package manager), **Jobman** (OTA blocker), and **KOReader**, and
   confirm over-the-air updates are blocked so the jailbreak survives.
4. **Debian 12 (bookworm) armhf userland** — a loop-mounted ext4 image entered via `chroot` on top of
   Amazon's own kernel. Real `apt`, `python3`, a shell, and custom apps that draw to the screen with
   `fbink` (ships with a live Bitcoin price panel). Fully reversible; firmware never touched.

Everything runs as `root` because modern Kindle scriptlets do. Built and verified end-to-end on a
**Kindle 10th generation (codename KT4), firmware 5.18.1.1.1**, and written so the method transfers to
other models and firmware.

> For hardware you own. See [Disclaimer](#disclaimer).

## Why you might want it

- A real **root shell** on the device, over a cable, with zero extra services installed.
- A clear map of the **modern** Kindle hacking stack (KUAL is dead; Scriptlets + KPM + Jobman).
- A transferable **[technique.md](technique.md)** so your next Kindle takes minutes, not an afternoon.
- A full **Debian 12 armhf** userland (`apt`, `python3`, a shell) for running your own apps — see
  **[kindle-linux/](kindle-linux/)**.
- A base for **KOReader**, live e-ink dashboards, cron jobs, and custom software on e-ink.

## Quick start

```sh
# 1. Jailbreak with SpringBreak (modern, needs no ad-supported device). See technique.md.
# 2. Scriptlets run as root: drop a .sh into the Kindle's `documents`, tap it on the home screen.

# On the Kindle: tap  scriptlets/usbnet.sh   (swaps USB -> ethernet, starts telnetd on USB only)

# On your computer:
python3 mac/ksh.py 'id; uname -a'     # clean one-shot command runner
nc 192.168.15.244 23                  # or an interactive raw root shell
```

Kindle is `192.168.15.244`; your host gets `192.168.15.200` by DHCP. A **reboot restores normal USB** —
the whole thing is reversible.

### Run Debian on it

Once you have a root shell, stand up the full Linux userland (details in **[kindle-linux/](kindle-linux/)**):

```sh
# On the device, as root (via the USB shell or a Scriptlet):
sh /mnt/us/linux/build-debian.sh     # once: builds a 1.5GB ext4 image + Debian rootfs
sh /mnt/us/linux/enter.sh            # drop into a Debian shell (apt, python3, ...)
sh /mnt/us/linux/panel-btc.sh 300    # live Bitcoin price on the e-ink screen
```

To undo it completely: `debian-down.sh` then `rm /mnt/base-us/debian.img`.

## How it works

```
 host (Mac/Linux)                 USB cable                 Kindle (root)
 +-----------------+        CDC / RNDIS ethernet        +--------------------+
 | en7  192.168.15 |  <------------------------------>  | usb0  192.168.15   |
 | .200 (DHCP)     |         telnet tcp/23 (USB)        | .244  telnetd      |
 +-----------------+                                    | udhcpd, BusyBox sh |
                                                        +--------------------+
```

1. `recon.sh` (tap once) reports the device: it confirms scriptlets run as `root`, that BusyBox has
   `telnetd`/`udhcpd`, and that the `g_ether` gadget module is present.
2. `usbnet.sh` unloads `g_mass_storage`, loads `g_ether`, assigns `usb0`, serves DHCP, and starts
   `telnetd -l /bin/sh -b 192.168.15.244:23` (USB only, never on Wi-Fi).
3. The host sees a new ethernet interface, DHCPs an address, and connects.

## Repository layout

| Path | What |
|---|---|
| **[technique.md](technique.md)** | The full reusable method, Phase 0 to Phase 5, for this and future devices |
| `scriptlets/recon.sh` | One-tap device recon (run on the Kindle) |
| `scriptlets/usbnet.sh` | Swap USB gadget to ethernet + DHCP + telnetd (run on the Kindle) |
| `mac/ksh.py` | Host-side telnet client with clean output: `python3 ksh.py 'cmd'` |
| `mac/kcmd` | Thin wrapper: `./kcmd 'cmd'` |
| **[kindle-linux/](kindle-linux/)** | The Debian 12 armhf userland: build/mount scripts, a live BTC e-ink panel, and its own README |
| &nbsp;&nbsp;`build-debian.sh` | Build the ext4 image + install the Debian rootfs (once) |
| &nbsp;&nbsp;`debian-up.sh` / `down` / `enter.sh` | Mount + bind / unmount / drop into a Debian shell |
| &nbsp;&nbsp;`panel-btc.sh`, `apps/btc.py` | Live Bitcoin price panel rendered to the screen (app template) |
| `device-notes/` | Per-device records: exact firmware, IPs, quirks, relaunch/revert, Linux build |

## Compatibility

| Jailbreak | Firmware | Needs ads? | Notes |
|---|---|---|---|
| WinterBreak | up to 5.18.0.x | no | patched on 5.18.1+ |
| AdBreak | 5.18.1 – 5.18.5 | **yes** (Special Offers) | no good without ads |
| **SpringBreak** | KT4/PW4 5.18.1.1.1, KT5/PW5 5.19.2+ | **no** | used here |

Always confirm your exact model and firmware against **kindlemodding.org** before running anything.

## Roadmap

- [x] Root shell over USB (`g_ether` + `udhcpd` + `telnetd`).
- [x] Foundation: KPM, Jobman (OTA block), KOReader.
- [x] **Debian 12 armhf** userland via chroot, with a live e-ink app (BTC panel).
- [ ] More apps on the same template: stocks tracker, home automation, ERP numbers.
- [ ] **Auto-start** the panel on boot / suppress the Amazon UI.
- [ ] Cross-compiled **dropbear** for real encrypted SSH over the same gadget.
- [ ] Auto-start USB-ethernet on boot (no tap), via a Jobman job or init hook.

## Star history

<div align="center">

[![Star History Chart](https://api.star-history.com/svg?repos=StarkAg/kindle-jailbreak&type=Date&theme=dark)](https://star-history.com/#StarkAg/kindle-jailbreak&Date)

If this saved you time, a star helps other Kindle tinkerers find it.

</div>

## Disclaimer

For **educational use on devices you own**. Jailbreaking may void your warranty and can brick a device
if done wrong. telnet here is cleartext but bound to the USB link only — do not expose it on Wi-Fi.
Keep Wi-Fi off except when installing packages to avoid an over-the-air re-patch. No affiliation with
Amazon; "Kindle" is a trademark of Amazon.

---

<sub>**Keywords:** Kindle jailbreak 2026, how to jailbreak Kindle, SpringBreak jailbreak, WinterBreak,
Kindle 10th generation, KT4, Kindle Paperwhite, firmware 5.18.1.1.1, KOReader install, KUAL, KPM,
Jobman, kindlemodding, e-ink hacking, Kindle root shell, Kindle USB networking, usbnet, g_ether gadget,
CDC ECM RNDIS, BusyBox telnetd, udhcpd, armv7l, armhf, custom software on Kindle, e-reader Linux, block OTA updates,
Debian on Kindle, Debian armhf chroot, run Linux on Kindle, fbink e-ink apps, Bitcoin price on Kindle, custom OS.</sub>
