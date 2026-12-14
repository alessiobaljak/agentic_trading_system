"""Prova 59: scarico Yahoo dei 6 fondi per paese (EWJ, EWY, EWT, EWH, EWA, EWS), giornaliero, 2016-01-04 / 2024-12-31 (vault).
Salva in stock/ricerca/dati/p59_yahoo_<SIMBOLO>.csv (Open, High, Low, Close, AdjClose, Volume).
    python3 -m stock.ricerca.prova_059.scarica
"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

FONDI = ["EWJ", "EWY", "EWT", "EWH", "EWA", "EWS"]
INIZIO = "2016-01-04"


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"p59_yahoo_{s}.csv"
    if not f.exists():
        import yfinance as yf
        d = yf.download(s, start=INIZIO, end="2025-01-01", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.rename(columns={"Adj Close": "AdjClose"})
        d = vault.taglia(d)
        vault.controlla_serie(d)
        d.to_csv(f)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True)).sort_index()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


if __name__ == "__main__":
    for s in FONDI:
        d = fondo(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "aperture vuote", int((d["Open"] <= 0).sum() + d["Open"].isna().sum()))
