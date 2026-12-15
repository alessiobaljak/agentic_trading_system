"""Prova 60: scarico dei tassi FRED DFF (fondi federali, giornaliero) e DTB3 (buoni a 3 mesi), fino al 31/12/2024 (vault).
NON scarica: legge in sola lettura i file gia' scaricati dalla prova 61 (decisione della sessione principale, 15 dicembre 2026).
    python3 -m stock.ricerca.prova_060.scarica   # solo controllo"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

SERIE = ["DFF", "DTB3"]


def tasso(s: str) -> pd.Series:
    f = DATI / f"p61_fred_{s}.csv"
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
    vault.controlla_serie(d)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in SERIE:
        x = tasso(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()))
