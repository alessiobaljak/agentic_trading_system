"""Prova 073: conto a parte sul 2015 (storia dal 2014, ordini dal 1° gennaio 2015, interessi a zero). Le 24 coppie, V1. Riprende da dove era arrivato."""
from __future__ import annotations
import pickle
import sys
import time
import numpy as np
import pandas as pd
from forex.ricerca.prova_073.calcolo import PASSAGGIO, U, gira, prepara
from forex.ricerca.prova_073.lancia import GRUPPO

CAL = pd.bdate_range("2015-01-02", "2015-01-30")
GRIGLIA = pd.date_range("2015-01-01", "2015-01-31", freq="min", inclusive="left").as_unit("us").asi8


def main():
    limite = float(sys.argv[1]) if len(sys.argv) > 1 else 50
    f = PASSAGGIO / "anno2015.pkl"; inizio = time.time()
    z = pickle.loads(f.read_bytes()) if f.exists() else dict(fatte={}, E=np.zeros(len(GRIGLIA)))
    for c in GRUPPO:
        if c in z["fatte"]: continue
        x = prepara(c, anni=(2014, 2015), dal="2015-01-01", cal=CAL, con_tassi=False)
        y = gira(x, 1, minuti=True)
        i = np.searchsorted(x["t"].asi8, GRIGLIA, "right") - 1
        z["E"] += np.where(i >= 0, y["emin"][np.maximum(i, 0)], 0.0) * U
        z["fatte"][c] = np.diff(y["conto"] * U, prepend=0.0)
        if time.time() - inizio > limite: break
    f.write_bytes(pickle.dumps(z))
    print(len(z["fatte"]), "/ 24")


if __name__ == "__main__":
    main()
