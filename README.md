# Kindle-Jailbreak

Personal toolkit + playbook for jailbreaking a Kindle I own and turning it into an open
Linux device with a **root shell over the USB cable** — no SSH package, no cloud, just the
cable. Built and verified on a **Kindle 10th gen (KT4), firmware 5.18.1.1.1**.

## What's here

```
technique.md              Reusable step-by-step method for THIS and future devices
scriptlets/
  recon.sh                One-tap device recon (run on the Kindle)
  usbnet.sh               Swap USB gadget to ethernet + DHCP + telnetd (run on the Kindle)
mac/
  ksh.py                  Host-side client: python3 ksh.py 'command'  (clean output)
  kcmd                    Wrapper: ./kcmd 'command'
device-notes/
  kindle-kt4-5.18.1.1.1.md  Exact record for the KT4 (IPs, relaunch, revert)
```

## TL;DR

1. Jailbreak with **SpringBreak** (modern, no ads needed). See `technique.md` Phase 1–2.
2. Scriptlets run as **root** — drop `.sh` into `documents`, tap it on the home screen.
3. `scriptlets/usbnet.sh` swaps the USB gadget to ethernet and starts `telnetd` bound to USB only.
4. From the Mac: `python3 mac/ksh.py 'id'` or `nc 192.168.15.244 23`.

Kindle = `192.168.15.244`, host = `192.168.15.200` (DHCP). Reboot restores normal USB.

## Safety

- Only for hardware you own.
- telnet is cleartext but bound to the USB link only (not Wi-Fi).
- Keep Wi-Fi off unless installing packages, to avoid an OTA re-patch. Block OTA with Jobman.

Full details and a transferable method for future devices: **[technique.md](technique.md)**.
