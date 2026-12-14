"""Prova 54: scarico del Bitcoin giornaliero (Yahoo, BTC-USD), 1 gennaio 2016 - 31 dicembre 2024 (vault: nessuna riga dopo).
Salva in stock/ricerca/dati/p54_btc_usd.csv (colonne Date, Open, High, Low, Close, Volume; Date = giorno UTC).   python3 -m stock.ricerca.prova_054.scarica
Il Close del giorno D e' il prezzo alle 00:00 UTC del giorno D+1."""
from __future__ import annotations

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

URL = "https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD?period1=1451606400&period2=1735689600&interval=1d"
FILE = DATI / "p54_btc_usd.csv"


def leggi() -> pd.DataFrame:
    if not FILE.exists():
        r = requests.get(URL, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        res = r.json()["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        d = pd.DataFrame(q, index=pd.to_datetime(res["timestamp"], unit="s").normalize())
        d.index.name = "Date"
        d = vault.taglia(d[["open", "high", "low", "close", "volume"]].rename(columns=str.capitalize).sort_index())
        vault.controlla_serie(d)
        d.to_csv(FILE)
    return pd.read_csv(FILE, index_col=0, parse_dates=True)


if __name__ == "__main__":
    d = leggi()
    print(len(d), d.index[0].date(), d.index[-1].date(), "vuoti", int(d["Close"].isna().sum()), "date duplicate", int(d.index.duplicated().sum()),
          "buchi", int((d.index.to_series().diff().dropna() != pd.Timedelta(days=1)).sum()))
