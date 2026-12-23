"""Prova 155: scarico. Niente dopo il 31/12/2024 (taglio prima di salvare). Lancio dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_155.scarica"""
import io
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
LUNGHI, CORTI = ["SSO", "QLD", "DDM"], ["SDS", "QID", "DXD"]
URL = "https://accounts.profunds.com/etfdata/ByFund/{}-historical_nav.csv"


def salva(d, f):
    vault.controlla_serie(d)
    d.to_csv(f, index_label="data")


def proshares(s):
    f = DATI / f"proshares_{s}.csv"
    if f.exists():
        return
    r = requests.get(URL.format(s), timeout=90, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d.index = pd.to_datetime(d.pop("Date"), format="%m/%d/%Y")
    d = vault.taglia(d.sort_index())
    salva(d, f)
    with (DATI / "intestazioni.txt").open("a") as g:
        g.write(f"{s} Last-Modified: {r.headers.get('Last-Modified')} ; scaricato {pd.Timestamp.now(tz='UTC').isoformat()}\n")


def yahoo(s, nome):
    f = DATI / f"yahoo_{nome}.csv"
    fs = DATI / f"split_{nome}.csv"
    if f.exists() and fs.exists():
        return
    import yfinance as yf
    t = yf.Ticker(s)
    d = t.history(start="2005-01-01", end="2025-01-01", auto_adjust=False, actions=True)
    assert len(d)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    salva(vault.taglia(d.rename(columns={"Adj Close": "AdjClose"})), f)
    sp = d.get("Stock Splits", pd.Series(dtype=float))
    salva(vault.taglia(sp[sp != 0].rename("rapporto").to_frame()), fs)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    for s in LUNGHI + CORTI:
        proshares(s)
    for s in LUNGHI + CORTI + ["SPY"]:
        yahoo(s, s)
    yahoo("^VIX", "VIX")
    print("fatto:", len(list(DATI.glob("*.csv"))), "file")
