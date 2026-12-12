"""Prova 22: scarica i file quindicinali delle vendite allo scoperto FINRA (dal 29/12/2017 al 31/12/2024). Riprende da dove era arrivato.
Per ogni mese cerca il file di meta' mese (15 e i giorni vicini) e quello di fine mese (ultimo giorno e i sei prima); un 403 vale «non esiste».
Salva solo le colonne usate in stock/ricerca/dati/p22_finra/shrtAAAAMMGG.csv.gz. Intestazione generica, al massimo 4 richieste al secondo."""
from __future__ import annotations

import calendar
import csv
import gzip
import io
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

RADICE = Path(__file__).resolve().parents[3]
OUT = RADICE / "stock/ricerca/dati/p22_finra"
URL = "https://cdn.finra.org/equity/otcmarket/biweekly/shrt{}.csv"
COL = ["symbolCode", "currentShortPositionQuantity", "previousShortPositionQuantity", "averageDailyVolumeQuantity", "daysToCoverQuantity",
       "changePercent", "settlementDate"]
S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni/1.0"})
_u = [0.0]


def prendi(url: str):
    for t in range(5):
        att = 0.25 - (time.time() - _u[0])
        if att > 0:
            time.sleep(att)
        _u[0] = time.time()
        try:
            r = S.get(url, timeout=90)
        except requests.RequestException as e:
            print("errore rete", e, flush=True)
            time.sleep(30)
            continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 403 or r.status_code == 404:
            return None
        print("stato", r.status_code, url, flush=True)
        time.sleep(60)
    raise RuntimeError(url)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    trovati = []
    for anno in range(2017, 2025):
        for mese in range(1, 13):
            if (anno, mese) < (2017, 12):
                continue
            ult = calendar.monthrange(anno, mese)[1]
            for gruppo in ([15, 14, 13, 12, 11, 16, 17, 10], list(range(ult, ult - 8, -1))):
                for g in gruppo:
                    if g < 1:
                        continue
                    s = date(anno, mese, g)
                    if s.weekday() >= 5 or s > date(2024, 12, 31) or s < date(2017, 12, 29):
                        continue
                    f = OUT / f"shrt{s:%Y%m%d}.csv.gz"
                    if f.exists():
                        trovati.append(s); break
                    c = prendi(URL.format(f"{s:%Y%m%d}"))
                    if c is not None:
                        d = pd.read_csv(io.BytesIO(c), sep="|", usecols=lambda x: x in COL, dtype={"symbolCode": str}, quoting=3)
                        d.to_csv(f, index=False, compression="gzip")
                        trovati.append(s)
                        break
    print(len(trovati), "file; primo", min(trovati), "ultimo", max(trovati), flush=True)
    (OUT / "elenco.txt").write_text("\n".join(f"{s:%Y-%m-%d}" for s in trovati))


if __name__ == "__main__":
    main()
