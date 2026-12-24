# Kindle Linux — Debian armhf userland on a Kindle KT4

A real Debian 12 (bookworm) `armhf` userland running on a jailbroken Kindle
(10th gen, codename KT4, firmware 5.18.1.1.1), entered via `chroot` on top of
Amazon's own lab126 kernel. Gives you `apt`, `python3`, a real shell, and the
ability to run custom apps that draw to the eink screen via `fbink`.

Proven working: `apt update`, `python3` + `requests`, a live Bitcoin price
panel rendered to the screen, and full teardown/remount recovery after a
simulated reboot.

## Why a chroot, not a replacement OS

The Kindle bootloader is signed and locked, and the eink (EPDC), Wi-Fi and
touch drivers exist **only** in the lab126 kernel — there is no mainline
driver for this panel. Wiping the firmware or swapping the kernel is a
permanent brick with no recovery. So we keep Amazon's kernel and replace only
the *userland* we run our apps in. The device itself already works this way
(the Kindle framework runs apps in chroots under `/var/tmp/chroot`).

This is fully reversible and does **not** make the device slower: the Kindle
UI keeps running untouched; our Debian apps only use CPU/RAM while active.

## Layout

| File | Role |
|------|------|
| `build-debian.sh` | One-time: builds the ext4 image and installs the Debian rootfs |
| `debian-up.sh`    | Mount the image + bind `/proc /sys /dev /dev/pts` (idempotent; re-run after reboot) |
| `debian-down.sh`  | Unmount everything, detach the loop device |
| `enter.sh`        | `debian-up.sh` then drop into a Debian shell |
| `panel-btc.sh`    | Live BTC price panel: fetch in the chroot, render to eink with fbink |
| `apps/btc.py`     | BTC/USD fetcher (Coinbase primary, CoinGecko fallback) |

On the device these live in `/mnt/us/linux/` (apps in
`/var/tmp/debian/root/panel/`). The image file is
`/mnt/base-us/debian.img` (1.5 GB, ext4).

## Build (once)

From a root shell on the device (USB root shell, or run as a Scriptlet):

```sh
sh /mnt/us/linux/build-debian.sh
```

Turn Wi-Fi ON only for the download; it can go back off afterwards. The build
fetches a ~76 MB rootfs tarball, verifies its SHA-256, and extracts it.

### Memory-safety (important on this 512 MB device)

- The image lives on **`/mnt/base-us`** (raw kernel vfat), *not* `/mnt/us`
  (fsp FUSE). Large writes through FUSE exhaust RAM and the writer is killed
  mid-`dd`.
- `dd` is chunked and a background flusher runs `sync` + `drop_caches` so the
  page cache never balloons.
- FAT caps one file at 4 GB; keep the image well under that.
- Loop nodes are `/dev/loop/N` (subdirectory style), not `/dev/loop1`. We use
  `/dev/loop/20` (0–11 are taken by the system).

## Use

```sh
sh /mnt/us/linux/enter.sh          # Debian shell
```

Inside, set up an app once:

```sh
apt update
apt install -y python3 python3-requests ca-certificates
```

Run the live BTC panel on the screen (default refresh 300 s):

```sh
sh /mnt/us/linux/panel-btc.sh 300
```

After a **reboot** the mounts are gone (image file survives). Re-run
`debian-up.sh` (or `enter.sh` / `panel-btc.sh`, which call it) to bring it
back. Nothing re-downloads.

## Reversibility — remove everything

```sh
sh /mnt/us/linux/debian-down.sh
rm -f /mnt/base-us/debian.img
rm -rf /mnt/us/linux
```

That reclaims the 1.5 GB and leaves the Kindle exactly as it was. The lab126
firmware was never touched.

## Writing more apps

The pattern is: poll data in the chroot (full Debian Python/toolchain) →
print lines → render with `fbink` on a timer. `panel-btc.sh` + `apps/btc.py`
are the template. Planned next: stocks tracker, home automation, ERP numbers.

`fbink` syntax notes: `-S <N>` is font scale (separate token, e.g. `-S 5`),
`-y <row>` is the text row, `-k` clears. There is **no** screenshot/PNG
output — view the result on the device itself.
