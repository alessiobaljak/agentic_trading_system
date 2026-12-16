"""Prova 74: scarica da Yahoo («Mozilla/5.0», una richiesta al secondo) 10 fondi e da FRED 5 serie. Nessun rendimento calcolato qui.
Fino al 31/12/2024 (periodo chiuso: period2 = 1735603200 = 31 dicembre 2024 00:00 UTC, quindi l'ultimo giorno e' il 30 dicembre).
    python3 -m stock.ricerca.prova_074.scarica          # un file per serie in dati/p74/
FRED: requests, e se rifiutato curl.
"""
from __future__ import annotations

import io
import subprocess
import sys
import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

D = DATI / "p74"
FONDI = ["IWD", "IWF", "XLE", "XLF", "XLB", "XLI", "XLK", "XLY", "XLV", "XLU"]
FRED = ["DFII10", "DGS10", "T10YIE", "DFF", "DTB3"]
URL_Y = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
PAR = {"period1": 1167782400, "period2": 1735603200, "interval": "1d"}   # 3 gennaio 2007 00:00 UTC
URL_F = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2006-01-01&coed=2024-12-31"


def yahoo(s: str) -> pd.DataFrame:
    r = requests.get(URL_Y.format(s=s), params=PAR, headers={"User-Agent": "Mozilla/5.0"}, timeout=40)
    r.raise_for_status()
    j = r.json()["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    off = j["meta"].get("gmtoffset", -18000)
    idx = pd.to_datetime(pd.Series(j["timestamp"]) + off, unit="s").dt.normalize()
    d = pd.DataFrame({"data": idx, "Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "Volume": q["volume"]})
    d["AdjClose"] = j["indicators"]["adjclose"][0]["adjclose"]
    return vault.taglia(d.dropna(subset=["Close"]).drop_duplicates("data").set_index("data"))


def fred(s: str) -> pd.DataFrame:
    url = URL_F.format(s=s)
    try:
        r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        testo = r.text
    except Exception:
        testo = subprocess.run(["curl", "-s", "-L", "--max-time", "60", url], capture_output=True, text=True, check=True).stdout
    d = pd.read_csv(io.StringIO(testo))
    d.columns = ["data", "valore"]
    d["valore"] = pd.to_numeric(d["valore"], errors="coerce")
    d["data"] = pd.to_datetime(d["data"])
    return vault.taglia(d.set_index("data"))


def principale() -> None:
    D.mkdir(exist_ok=True)
    for s in FONDI:
        f = D / f"{s}.csv"
        if not f.exists():
            yahoo(s).to_csv(f)
            time.sleep(1.1)
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        print(s, len(d), d.index.min().date(), d.index.max().date())
    for s in FRED:
        f = D / f"fred_{s}.csv"
        if not f.exists():
            fred(s).to_csv(f)
            time.sleep(1.1)
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        print(s, len(d), int(d["valore"].notna().sum()), d.index.min().date(), d.index.max().date())


if __name__ == "__main__":
    sys.exit(principale())
