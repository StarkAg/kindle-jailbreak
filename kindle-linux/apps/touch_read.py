#!/usr/bin/env python3
"""touch_read.py - Emit one tap per line from the Kindle touchscreen.

Reads the Cypress multitouch device (/dev/input/event2 on KT4) and prints
"x y" to stdout on every finger-up, using the last reported touch position.
The shell launcher reads these lines to decide which card was tapped.

Coordinates come out already in panel space (X 0..W-1, Y 0..H-1). If the
digitizer orientation doesn't match the display, set env flips:
  TOUCH_FLIP_X=1   mirror X        (x -> W-1-x)
  TOUCH_FLIP_Y=1   mirror Y        (y -> H-1-y)
  TOUCH_SWAP=1     swap X and Y    (applied before the flips)
  TOUCH_W, TOUCH_H   panel size (default 600x800)

Debounced: one physical press yields at most one line. A release only
counts as a tap if the finger barely moved (TOUCH_MOVE_MAX px, default 40)
and at least TOUCH_DEBOUNCE ms (default 500) have passed since the last
emit, so a drag or a bouncy contact can't fire several page switches.

Line-buffered so the reader sees taps immediately.
"""
import os
import struct
import sys
import time

DEV = os.environ.get("TOUCH_DEV", "/dev/input/event2")
W = int(os.environ.get("TOUCH_W", "600"))
H = int(os.environ.get("TOUCH_H", "800"))
FLIP_X = os.environ.get("TOUCH_FLIP_X", "0") == "1"
FLIP_Y = os.environ.get("TOUCH_FLIP_Y", "0") == "1"
SWAP = os.environ.get("TOUCH_SWAP", "0") == "1"
MOVE_MAX = int(os.environ.get("TOUCH_MOVE_MAX", "40"))
DEBOUNCE = float(os.environ.get("TOUCH_DEBOUNCE", "500")) / 1000.0

# Linux input_event on 32-bit userspace: time(2*long=8) + type(H) + code(H) + value(i)
EV_FMT = "iiHHi"
EV_SIZE = struct.calcsize(EV_FMT)  # 16 on armhf

EV_SYN, EV_KEY, EV_ABS = 0x00, 0x01, 0x03
SYN_REPORT = 0x00
BTN_TOUCH = 0x14A
ABS_MT_POSITION_X = 0x35
ABS_MT_POSITION_Y = 0x36
ABS_MT_TRACKING_ID = 0x39


LOG = os.environ.get("TOUCH_LOG", "")


def emit(x, y):
    rawx, rawy = x, y
    if SWAP:
        x, y = y, x
    if FLIP_X:
        x = (W - 1) - x
    if FLIP_Y:
        y = (H - 1) - y
    x = max(0, min(W - 1, x))
    y = max(0, min(H - 1, y))
    sys.stdout.write("%d %d\n" % (x, y))
    sys.stdout.flush()
    if LOG:
        try:
            with open(LOG, "a") as fh:
                fh.write("raw=%d,%d -> %d %d\n" % (rawx, rawy, x, y))
        except Exception:
            pass


def main():
    f = open(DEV, "rb", buffering=0)
    lx = ly = -1
    dx = dy = -1          # position where this contact began
    emitted = True        # nothing to emit until a touch-down happens
    last_emit = 0.0       # monotonic time of the previous accepted tap

    def down():
        nonlocal emitted, dx, dy
        emitted = False
        dx = dy = -1

    def up():
        nonlocal emitted, last_emit
        if emitted or lx < 0 or ly < 0:
            return
        emitted = True                       # one line per press, moved or not
        if dx >= 0 and (abs(lx - dx) > MOVE_MAX or abs(ly - dy) > MOVE_MAX):
            return                           # a drag, not a tap
        now = time.monotonic()
        if now - last_emit < DEBOUNCE:
            return                           # too soon after the last tap
        last_emit = now
        emit(lx, ly)

    while True:
        data = f.read(EV_SIZE)
        if not data or len(data) < EV_SIZE:
            continue
        _s, _u, etype, code, value = struct.unpack(EV_FMT, data)
        if etype == EV_ABS:
            if code == ABS_MT_POSITION_X:
                lx = value
                if dx < 0:
                    dx = value
            elif code == ABS_MT_POSITION_Y:
                ly = value
                if dy < 0:
                    dy = value
            elif code == ABS_MT_TRACKING_ID:
                if value == -1:            # finger lifted (type B)
                    up()
                else:                      # new contact
                    down()
        elif etype == EV_KEY and code == BTN_TOUCH:
            if value == 1:
                down()
            elif value == 0:               # release
                up()


if __name__ == "__main__":
    main()
