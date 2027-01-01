"""Calcola le operazioni: versione A su tutte le coppie, B e C sulle 28 (al massimo 2 processi)."""
import json, sys
from multiprocessing import Pool
from pathlib import Path
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_010 import motore

FUORI = Path("forex/ricerca/dati/p010")
VERSIONI = {"A": (1.0, False), "B": (1.5, False), "C": (1.0, True)}


def una(coppia):
    p = motore.prepara(coppia); cambi = motore.cambio(coppia); salti = {}
    for v, (k, r) in VERSIONI.items():
        if v != "A" and coppia not in PRINCIPALI + INCROCI: continue
        ops, salti[v] = motore.segnali(p, k, r)
        motore.conti(coppia, ops, cambi).to_parquet(FUORI / f"{coppia}_{v}.parquet")
    (FUORI / f"{coppia}_salti.json").write_text(json.dumps(salti))
    print(coppia, flush=True)


if __name__ == "__main__":
    FUORI.mkdir(parents=True, exist_ok=True)
    with Pool(2, maxtasksperchild=4) as pool: pool.map(una, TUTTE, chunksize=1)
