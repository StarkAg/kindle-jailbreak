#!/usr/bin/env python3
"""stock.py - Fetch a live quote + intraday series for the Kindle screen.

Runs inside the Debian chroot (needs python3-requests). Returns the data dict
that voucher_screen.render() expects. Reads voucher state from a file so the
screen can show RUNNING / IDLE.

Env:
  VQ_SYMBOL   Yahoo symbol      (default SYMBIOTEC.NS)
  VQ_NAME     display name      (default Symbiotec Pharmalab Ltd)
  VQ_TICKER   small ticker line (default NSE : SYMBIOTEC)
  VQ_STATE    path to state file (default /root/panel/voucher.state)
"""
import os
import time

import requests

SYMBOL = os.environ.get("VQ_SYMBOL", "SYMBIOTEC.NS")
NAME = os.environ.get("VQ_NAME", "Symbiotec Pharmalab Ltd")
TICKER = os.environ.get("VQ_TICKER", "NSE : SYMBIOTEC")
STATE = os.environ.get("VQ_STATE", "/root/panel/voucher.state")


def read_voucher():
    try:
        with open(STATE) as f:
            txt = f.read().strip()
    except Exception:
        return {"running": False}
    if not txt:
        return {"running": False}
    parts = dict(p.split("=", 1) for p in txt.split("\n") if "=" in p)
    return {
        "running": parts.get("running", "0") == "1",
        "since": parts.get("since", ""),
        "hint": parts.get("hint", "tap the Voucher Queue book"),
    }


def fetch_stock():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + SYMBOL
    r = requests.get(
        url,
        params={"range": "1d", "interval": "5m"},
        headers={"User-Agent": "kindle-voucher/1.0"},
        timeout=12,
    )
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    meta = res["meta"]
    price = meta.get("regularMarketPrice")
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    closes = res.get("indicators", {}).get("quote", [{}])[0].get("close", []) or []
    spark = [c for c in closes if c is not None]
    change = (price - prev) if (price is not None and prev is not None) else None
    pct = (change / prev * 100) if (change is not None and prev) else None
    return {
        "name": NAME, "ticker_label": TICKER,
        "price": price, "prevClose": prev,
        "change": change, "pct": pct,
        "currency": meta.get("currency", "INR"),
        "spark": spark, "source": "Yahoo Finance",
    }


def fetch():
    data = {"time": time.strftime("%H:%M"), "voucher": read_voucher()}
    try:
        data["stock"] = fetch_stock()
    except Exception as e:
        data["stock"] = {
            "name": NAME, "ticker_label": TICKER, "price": None,
            "change": None, "pct": None, "currency": "INR",
            "spark": [], "source": "offline (%s)" % type(e).__name__,
        }
    return data


if __name__ == "__main__":
    import json
    print(json.dumps(fetch()))
