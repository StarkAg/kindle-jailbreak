#!/usr/bin/env python3
"""btc.py - Fetch the spot BTC/USD price. Runs inside the Debian chroot.

Prints two lines:
    BTC/USD  $<price>
    src=<source> at <HH:MM:SS>

Coinbase is primary; CoinGecko is the fallback.
"""
import time

import requests


def coinbase():
    r = requests.get(
        "https://api.coinbase.com/v2/prices/BTC-USD/spot", timeout=10
    )
    r.raise_for_status()
    return float(r.json()["data"]["amount"]), "coinbase"


def coingecko():
    r = requests.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={"ids": "bitcoin", "vs_currencies": "usd"},
        timeout=10,
    )
    r.raise_for_status()
    return float(r.json()["bitcoin"]["usd"]), "coingecko"


def main():
    price = src = None
    for fn in (coinbase, coingecko):
        try:
            price, src = fn()
            break
        except Exception:
            continue

    if price is None:
        print("BTC/USD  --")
        print("src=offline at " + time.strftime("%H:%M:%S"))
        return

    print("BTC/USD  ${:,.0f}".format(price))
    print("src={} at {}".format(src, time.strftime("%H:%M:%S")))


if __name__ == "__main__":
    main()
