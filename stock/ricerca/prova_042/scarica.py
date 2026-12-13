"""Prova 42: scarica HYG (Yahoo, una chiamata), tagliato al 31/12/2024, in dati/p42_yahoo_HYG.csv (colonne come p28_yahoo_IEF.csv)."""
from __future__ import annotations
import pandas as pd
import yfinance as yf
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

FILE = DATI / "p42_yahoo_HYG.csv"


def scarica() -> pd.DataFrame:
    if FILE.exists():
        return pd.read_csv(FILE, index_col=0, parse_dates=True)
    d = yf.download("HYG", start="2007-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.rename(columns={"Adj Close": "AdjClose"})
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(FILE)
    return d


if __name__ == "__main__":
    d = scarica()
    print("HYG", len(d), d.index[0].date(), d.index[-1].date(), "nan AdjClose:", int(d["AdjClose"].isna().sum()))
