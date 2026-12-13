"""Prova 43: scarica gli 8 fondi con leva (Yahoo, prezzi giornalieri non aggiustati + AdjClose) tagliati al 31/12/2024 in dati/p43_yahoo_<SIMBOLO>.csv,
e le barre di controllo di Alpaca (2016-2024, aggiustamento «all») tramite dati_comuni.barre_alpaca."""
from __future__ import annotations
import pandas as pd
import yfinance as yf
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, barre_alpaca

COPPIE = {"TQQQ_SQQQ": ("TQQQ", "SQQQ"), "UPRO_SPXU": ("UPRO", "SPXU"), "SOXL_SOXS": ("SOXL", "SOXS"), "TNA_TZA": ("TNA", "TZA")}
SIMBOLI = [s for c in COPPIE.values() for s in c]


def scarica(s: str) -> pd.DataFrame:
    f = DATI / f"p43_yahoo_{s}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = yf.download(s, start="2008-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.rename(columns={"Adj Close": "AdjClose"})
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


def alpaca(s: str) -> pd.DataFrame:
    d = barre_alpaca(s, "1Day", "2016-01-01", "2024-12-31", "all")
    if len(d):
        d.index = d.index.tz_localize(None).normalize()
    return d


if __name__ == "__main__":
    for s in SIMBOLI:
        d = scarica(s)
        a = alpaca(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "nan:", int(d["AdjClose"].isna().sum()), "| alpaca", len(a))
