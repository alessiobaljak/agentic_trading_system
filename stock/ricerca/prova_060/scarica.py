"""Prova 60: scarico dei tassi FRED DFF (fondi federali, giornaliero) e DTB3 (buoni a 3 mesi), fino al 31/12/2024 (vault).
Salva in stock/ricerca/dati/p60_fred_DFF.csv e p60_fred_DTB3.csv.   python3 -m stock.ricerca.prova_060.scarica"""
from __future__ import annotations

import io

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

SERIE = ["DFF", "DTB3"]


def tasso(s: str) -> pd.Series:
    f = DATI / f"p60_fred_{s}.csv"
    if not f.exists():
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2015-01-01&coed=2024-12-31",
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["Date", s]
        d["Date"] = pd.to_datetime(d["Date"])
        d[s] = pd.to_numeric(d[s], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(f)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in SERIE:
        x = tasso(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()))
