#!/usr/bin/env python3
"""power_read.py - Emit "POWER" on each power-button press.

Reads the Kindle power key (/dev/input/event1, the bd71827-power PMIC key,
which is where KEY_POWER actually fires on the KT4) and prints
a single line "POWER" to stdout on every key-down, debounced. The launcher
(home.sh) reads these lines from the same FIFO as the touch taps and toggles
the front light. Kept separate from the display/light control because this
runs inside the Debian chroot, which has no lipc binaries - the base-system
shell does the actual toggle.

Env:
  POWER_DEV        input device (default /dev/input/event1)
  POWER_DEBOUNCE   ms between accepted presses (default 400)
"""
import os
import struct
import sys
import time

DEV = os.environ.get("POWER_DEV", "/dev/input/event1")
DEBOUNCE = float(os.environ.get("POWER_DEBOUNCE", "400")) / 1000.0

EV_FMT = "iiHHi"               # input_event on 32-bit armhf: 16 bytes
EV_SIZE = struct.calcsize(EV_FMT)
EV_KEY = 0x01


def main():
    f = open(DEV, "rb", buffering=0)
    last = 0.0
    while True:
        data = f.read(EV_SIZE)
        if not data or len(data) < EV_SIZE:
            continue
        _s, _u, etype, _code, value = struct.unpack(EV_FMT, data)
        # event0 carries only the power key; any key-down is a press.
        if etype == EV_KEY and value == 1:
            now = time.monotonic()
            if now - last < DEBOUNCE:
                continue
            last = now
            sys.stdout.write("POWER\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
