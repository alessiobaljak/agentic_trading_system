"""Prova 58: scarico Yahoo di UVXY e SVXY (giornaliero, auto_adjust=False), tagliato al 31/12/2024, in dati/p58_yahoo_<SIMBOLO>.csv.
    python3 -m stock.ricerca.prova_058.scarica   (una richiesta per serie; se il file esiste non si riscarica)"""
from __future__ import annotations
import pandas as pd
import yfinance as yf
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

SIMBOLI = ["UVXY", "SVXY"]


def file(s: str):
    return DATI / f"p58_yahoo_{s}.csv"


def scarica(s: str) -> pd.DataFrame:
    f = file(s)
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = yf.download(s, start="2011-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


if __name__ == "__main__":
    for s in SIMBOLI:
        d = scarica(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "close vuoti:", int(d["Close"].isna().sum()))
