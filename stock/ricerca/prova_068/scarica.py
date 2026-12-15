"""Prova 68: minuti di SPY (dalla cache dei blocchi della prova 8, con il volume) e di QQQ (da Alpaca), seduta normale 09:30-15:59, 2016-2024; tasso DFF.
    python3 -m stock.ricerca.prova_068.scarica
Nessun rendimento calcolato qui. I file della prova 8 non si toccano: i minuti di SPY si rileggono dalla stessa cache dei blocchi
(stesse richieste della prova 8, con anche la colonna Volume) e si controlla che Open e Close coincidano con spy_prova008_seduta.csv.gz."""
from __future__ import annotations

import io
import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, barre_alpaca

FILE = {s: DATI / f"p68_{s}_seduta.csv.gz" for s in ("SPY", "QQQ")}
FILE_DFF = DATI / "p68_fred_DFF.csv"
URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"


def blocchi():
    for a in range(2016, 2025):
        for m in (1, 4, 7, 10):
            ini = pd.Timestamp(a, m, 1)
            fin = ini + pd.DateOffset(months=3)
            yield ini.strftime("%Y-%m-%d"), min(fin, pd.Timestamp(2025, 1, 1)).strftime("%Y-%m-%d")


def scarica(simbolo: str) -> pd.DataFrame:
    pezzi = []
    for ini, fin in blocchi():
        d = barre_alpaca(simbolo, "1Min", ini, fin)
        if len(d):
            mi = d.index.hour * 60 + d.index.minute
            pezzi.append(d[(mi >= 9 * 60 + 30) & (mi <= 15 * 60 + 59)][["Open", "Close", "Volume"]])
    m = pd.concat(pezzi)
    m = m[~m.index.duplicated()].sort_index()
    vault.controlla_serie(m, prova=68)
    m.to_csv(FILE[simbolo])
    return m


def dff():
    if not FILE_DFF.exists():
        r = requests.get(URL_FRED.format(s="DFF"), timeout=120)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["Date", "DFF"]
        d["Date"] = pd.to_datetime(d["Date"])
        d["DFF"] = pd.to_numeric(d["DFF"], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(FILE_DFF)


if __name__ == "__main__":
    for s in ("SPY", "QQQ"):
        t = time.time()
        m = scarica(s)
        print(s, len(m), m.index[0], m.index[-1], round(time.time() - t), "s", flush=True)
    dff()
    # controllo: i prezzi di SPY coincidono con quelli della prova 8 (che non si modifica)
    a = pd.read_csv(DATI / "spy_prova008_seduta.csv.gz", index_col=0)
    b = pd.read_csv(FILE["SPY"], index_col=0)
    print("SPY come prova 8: righe", len(a), len(b), "uguali:", a.index.equals(b.index) and (a[["Open", "Close"]].values == b[["Open", "Close"]].values).all())
