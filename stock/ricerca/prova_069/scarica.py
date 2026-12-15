"""Prova 69: dati giornalieri di TQQQ e SOXL (frazionamenti corretti = «split», e non corretti = «raw») dal 2015 al 2024, VXN di Cboe, DTB3.
    python3 -m stock.ricerca.prova_069.scarica
Nessun rendimento calcolato qui. Tutto passa da vault.taglia (niente dopo il 31 dicembre 2024)."""
from __future__ import annotations

import io

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.contanti import _leggi as leggi_dtb3
from stock.ricerca.dati_comuni import DATI, barre_alpaca

SIMBOLI = ("TQQQ", "SOXL")
FILE_VXN = DATI / "p69_cboe_VXN.csv"
URL_VXN = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VXN_History.csv"


def giornalieri(simbolo: str, tipo: str) -> pd.DataFrame:
    """tipo = 'split' (corretti per frazionamenti e raggruppamenti, non per i dividendi) o 'raw' (come quotati allora). Indice: data senza ora."""
    d = barre_alpaca(simbolo, "1Day", "2015-01-01", "2024-12-31", tipo)
    d = d.copy()
    d.index = d.index.tz_localize(None).normalize()
    vault.controlla_serie(d, prova=69)
    return d[["Open", "High", "Low", "Close", "Volume"]]


def vxn() -> pd.Series:
    if not FILE_VXN.exists():
        r = requests.get(URL_VXN, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = [c.strip().upper() for c in d.columns]
        d["DATE"] = pd.to_datetime(d["DATE"])
        d = vault.taglia(d.set_index("DATE").sort_index())
        vault.controlla_serie(d, prova=69)
        d.to_csv(FILE_VXN)
    d = pd.read_csv(FILE_VXN, index_col=0, parse_dates=True)
    return vault.taglia(d)["CLOSE"]


if __name__ == "__main__":
    for s in SIMBOLI:
        for t in ("split", "raw"):
            d = giornalieri(s, t)
            print(s, t, len(d), d.index[0].date(), d.index[-1].date())
    v = vxn()
    print("VXN", len(v), v.index[0].date(), v.index[-1].date(), "2016-2024:", len(v[v.index >= "2016-01-01"]))
    print("DTB3", len(leggi_dtb3()))
