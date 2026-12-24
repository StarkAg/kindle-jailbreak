# Voucher Queue + Symbiotec panel (Kindle eink)

A designed full-screen eink panel: a **Voucher Queue** start/status card plus a
live **Symbiotec Pharmalab** (`NSE: SYMBIOTEC`) price with an intraday
sparkline. Rendered as a grayscale PNG inside the Debian chroot (Pillow) and
pushed to the framebuffer with `fbink -g`. Runs entirely on the Kindle.

Tap the **Voucher Queue** book on the home screen to start it; tap
**Voucher Queue (Stop)** to stop.

## Files

| File | Role |
|------|------|
| `apps/voucher_screen.py` | The design: renders the 600x800 grayscale screen |
| `apps/stock.py` | Fetches the live quote + intraday series (Yahoo Finance) |
| `fonts/DejaVuSans*.ttf` | Bundled fonts (so render matches everywhere) |
| `config.env` | Symbol, labels, refresh interval, voucher command |
| `install-voucher.sh` | One-time: copy app into chroot + install Python deps |
| `panel-voucher.sh` | The refresh loop (fetch -> render -> fbink) |
| `scriptlets/Voucher Queue.sh` | Tap-to-start (goes in `/mnt/us/documents`) |
| `scriptlets/Voucher Queue (Stop).sh` | Tap-to-stop |

## Install (once)

Needs the Debian chroot already built (`build-debian.sh`). Copy this folder to
the device as `/mnt/us/linux/`, then from a root shell:

```sh
sh /mnt/us/linux/install-voucher.sh     # Wi-Fi ON for apt; turn it off after
cp "/mnt/us/linux/scriptlets/Voucher Queue.sh" /mnt/us/documents/
cp "/mnt/us/linux/scriptlets/Voucher Queue (Stop).sh" /mnt/us/documents/
```

`install-voucher.sh` installs `python3-pil` + `python3-requests` in the chroot
and copies the app + fonts to `/var/tmp/debian/root/panel/`.

## Use

- **Tap "Voucher Queue"** on the home screen: marks the queue running, runs the
  configured `VOUCHER_CMD` (if any), and draws the live panel, refreshing every
  `INTERVAL` seconds (default 60).
- **Tap "Voucher Queue (Stop)"** to stop the loop and show IDLE.
- Preview a single frame without tapping: `sh /mnt/us/linux/panel-voucher.sh --once`

Wi-Fi must be ON while the panel is refreshing (it fetches the quote). The quote
is delayed, not a real-time exchange feed.

## The voucher command

Shiv ERP does not run on the Kindle, so `VOUCHER_CMD` is blank by default and the
card just shows RUNNING/IDLE beside the live stock. If you later expose the
voucher queue as something the Kindle can reach (a URL to fetch, a script), set
`VOUCHER_CMD` in `config.env`.

## Change the stock

Edit `config.env`: `VQ_SYMBOL` (Yahoo symbol, e.g. `SYMBIOTEC.NS` for NSE,
`RELIANCE.NS`, or `AAPL`), `VQ_NAME`, `VQ_TICKER`.
