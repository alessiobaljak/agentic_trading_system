"""Prova 20: scarica le barre giornaliere «raw» e «split» (2016-2024) degli stessi simboli dell'universo, per riconoscere i frazionamenti.
Come dati_comuni._barre_molti ma con l'aggiustamento scelto. Gruppi da 50 simboli, tagliato al 31/12/2024 (vault). Lancio: python3 -m stock.ricerca.prova_020.scarica"""
from __future__ import annotations

import time

import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault


def barre(simboli, aggiustamento):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(5)
            continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], aggiustamento) + barre(simboli[m:], aggiustamento)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for b in bb:
                righe.append({"simbolo": s, "ora": b["t"], "Open": b["o"], "Close": b["c"]})
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def main():
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    for agg in ("raw", "split"):
        f = dc.DATI / f"p20_{agg}_universo.csv.gz"
        if f.exists():
            continue
        righe = []
        for i in range(0, len(simboli), 50):
            righe += barre(simboli[i:i + 50], agg)
        d = pd.DataFrame(righe)
        d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
        d = d[d["ora"] <= vault.FINE_SVILUPPO]
        d.to_csv(f, index=False)
        print(agg, d.shape)


if __name__ == "__main__":
    main()
