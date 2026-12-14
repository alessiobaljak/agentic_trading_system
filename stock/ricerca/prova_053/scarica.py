"""Prova 53: scarico dei dati FRED (WALCL, WTREGEN, RRPONTSYD, WRESBAL), senza chiave. Solo righe fino al 31/12/2024 (vault).
Salva in stock/ricerca/dati/p53_fred_<serie>.csv.   python3 -m stock.ricerca.prova_053.scarica"""
from __future__ import annotations

import io

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=2009-01-01&coed=2024-12-31"
SERIE = ["WALCL", "WTREGEN", "RRPONTSYD", "WRESBAL"]


def file_di(s: str):
    return DATI / f"p53_fred_{s}.csv"


def leggi(s: str) -> pd.Series:
    f = file_di(s)
    if not f.exists():
        r = requests.get(URL.format(s), timeout=120)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["Date", s]
        d["Date"] = pd.to_datetime(d["Date"])
        d[s] = pd.to_numeric(d[s], errors="coerce")        # i giorni senza valore sono "." -> NaN
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(f)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in SERIE:
        x = leggi(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()), "giorni_sett", x.index.dayofweek.value_counts().to_dict())
