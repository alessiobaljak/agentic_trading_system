"""Prova 28: scarica i prezzi giornalieri Yahoo dal 1996-01-01, tagliati al 31/12/2024, in dati/p28_yahoo_<simbolo>.csv (senza toccare dati_comuni)."""
from __future__ import annotations
import sys
import pandas as pd
import yfinance as yf
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_028.griglia import PAESI, CLASSI

def scarica(s: str) -> pd.DataFrame:
    f = DATI / f"p28_yahoo_{s}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = yf.download(s, start="1996-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
    vault.controlla_serie(d)
    d.to_csv(f)
    return d

if __name__ == "__main__":
    for s in PAESI + CLASSI:
        d = scarica(s)
        print(s, len(d), d.index[0].date() if len(d) else None, d.index[-1].date() if len(d) else None)
