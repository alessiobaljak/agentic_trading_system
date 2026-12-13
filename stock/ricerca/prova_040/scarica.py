"""Prova 40: scarica ^IRX (Yahoo, buono a 13 settimane, tasso annuo in %) tagliato al 31/12/2024 in dati/p40_yahoo_IRX.csv (usa dati_comuni.giornalieri_yahoo)."""
from __future__ import annotations

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, giornalieri_yahoo

FILE = DATI / "p40_yahoo_IRX.csv"

if __name__ == "__main__":
    d = giornalieri_yahoo(["^IRX"], inizio="2007-06-01")["^IRX"]   # scrive anche dati/yahoo_^IRX.csv (ignorato da git)
    vault.controlla_serie(d)
    d[["Close"]].to_csv(FILE)
    print(len(d), d.index[0].date(), d.index[-1].date(), "nan:", int(d["Close"].isna().sum()))
