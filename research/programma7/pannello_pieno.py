"""Il pannello di sviluppo con i cinque giorni mancanti del 2022 riempiti (26-28 febbraio e 1-2 aprile, circa 48 monete; backlog P72), senza toccare il pannello comune.
Le candele vere stanno in `pannello_pieno_giorni.csv` (interfaccia pubblica di Binance, prese una volta sola dalla sessione principale con `misure_f5/buco_2022.py`). Le prove che le usano lo scrivono nelle regole.
    pan = pannello_pieno.sviluppo()        # come vault.pannello_sviluppo(), con i giorni riempiti
Per rifare il file (solo la sessione principale): python3 -W ignore -m research.programma7.pannello_pieno"""
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc
from research.src import vault

FILE = Path(__file__).resolve().with_name("pannello_pieno_giorni.csv")
CAMPI = ("open", "high", "low", "close", "volume", "quote_volume", "taker_buy_quote_volume", "funding")


def riempi(pan: dict) -> dict:
    p = dict(pan)
    campi = [c for c in CAMPI if c in p]
    for c in campi:
        p[c] = np.array(p[c], copy=True)
    col = {s: j for j, s in enumerate(pan["simboli"])}
    for r in pd.read_csv(FILE).itertuples(index=False):
        j, k = col.get(r.simbolo), int(r.giorno) - pan["t0"]
        if j is None or not 0 <= k < len(p["close"]) or np.isfinite(p["close"][k, j]):
            continue
        for c in campi:
            v = getattr(r, c)
            if np.isfinite(v):
                p[c][k, j] = v
    return p


def sviluppo() -> dict:
    return riempi(vault.pannello_sviluppo())


def main():
    from research.miglioramenti.misure_f5 import buco_2022 as b
    vero = sc.pannello()
    pieno, fatti, no = b.pieno(vero)
    col = {s: j for j, s in enumerate(vero["simboli"])}
    righe = []
    for s, g in fatti:
        k = sc.giorno(*map(int, g.split("-"))) - vero["t0"]
        righe.append({"simbolo": s, "giorno": k + vero["t0"], "data": g} | {c: float(pieno[c][k, col[s]]) if c in pieno else np.nan for c in CAMPI})
    pd.DataFrame(righe).sort_values(["giorno", "simbolo"]).to_csv(FILE, index=False)
    print("riempiti", len(righe), "non trovati", len(no), sorted({s for s, _ in no}))


if __name__ == "__main__":
    main()
