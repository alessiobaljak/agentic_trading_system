"""Prova 34: scarica ^VIX, ^VIX3M, ^VVIX (Yahoo, una chiamata per indice), tagliati al 31/12/2024, in dati/p34_yahoo_<indice>.csv."""
from __future__ import annotations
import pandas as pd
import yfinance as yf
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

INDICI = ["^VIX", "^VIX3M", "^VVIX"]


def file(s: str):
    return DATI / f"p34_yahoo_{s.strip('^')}.csv"


def scarica(s: str) -> pd.DataFrame:
    f = file(s)
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = yf.download(s, start="2000-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


if __name__ == "__main__":
    for s in INDICI:
        d = scarica(s)
        print(s, len(d), d.index[0].date() if len(d) else None, d.index[-1].date() if len(d) else None,
              "nan close:", int(d["Close"].isna().sum()) if len(d) else None)
