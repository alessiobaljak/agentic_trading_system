"""Prova 376: lo scarto vero di IWM, TQQQ e TLT alle 9:35 e alle 15:50, con le funzioni della prova 375 (stessi giorni, stesse finestre, stessa regola).

    python3 -m stock.ricerca.prova_376.misura_fondi        # si ferma dopo 9 minuti e riprende da dove era; alla fine scrive per_fondo.csv
"""
from __future__ import annotations

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_030 import scarica as S
from stock.ricerca.prova_375 import misura as M

S.LIMITE_MIN = 55                       # l'incarico: al massimo 60 richieste al minuto
QUI = Path(__file__).parent
FONDI = ["IWM", "TQQQ", "TLT"]
CELLE = QUI / "celle_fondi.csv"


def main() -> None:
    t0 = time.time()
    S.prova_sip()
    fatte = pd.read_csv(CELLE) if CELLE.exists() else pd.DataFrame(columns=["giorno", "finestra", "fondo"])
    gia = set(zip(fatte.giorno, fatte.finestra, fatte.fondo))
    lavori = [(g, o, s) for g in M.giorni() for o in M.FINESTRE for s in FONDI if (g, o, s) not in gia]
    print("da fare", len(lavori), flush=True)
    for i in range(0, len(lavori), 30):
        if time.time() - t0 > 500:
            print("pausa:", len(lavori) - i, "celle ancora da fare")
            return
        with ThreadPoolExecutor(3) as p:
            d = pd.DataFrame(list(p.map(M.una, lavori[i:i + 30]))).drop(columns=["codici"], errors="ignore")
        fatte = pd.concat([fatte, d], ignore_index=True)
        fatte.to_csv(CELLE, index=False)
    d = pd.read_csv(CELLE)
    v = d[d.mezzo_scarto.notna()].copy()
    v["basta"] = v[["dim_denaro", "dim_lettera"]].min(axis=1) * 100 * v.mid >= 10_000
    t = v.groupby(["fondo", "finestra"]).agg(celle=("mezzo_scarto", "size"), media=("mezzo_scarto", "mean"), mediana=("mezzo_scarto", "median"),
                                             p90=("mezzo_scarto", lambda x: x.quantile(0.9)), basta_10mila=("basta", "mean")).reset_index()
    t["costo_da_usare"] = t.p90.clip(lower=M.PAVIMENTO)
    t.to_csv(QUI / "per_fondo.csv", index=False)
    x = t.copy()
    for c in ("media", "mediana", "p90", "costo_da_usare"):
        x[c] = (x[c] * 100).round(4).astype(str) + "%"
    print(x.to_string(index=False))
    print("celle vuote o troncate:", int(d.mezzo_scarto.isna().sum()), "di cui troncate", int(d.troncata.sum()), "su", len(d))


if __name__ == "__main__":
    main()
