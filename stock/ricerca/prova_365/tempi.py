"""Prova 365: tempo di 2.000 formule a caso (solo valori; rendimenti messi a zero), fondi e azioni, con 3 processi."""
import sys
import time
import multiprocessing as mp
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motore as m
import ricerca as C

if __name__ == "__main__":
    for n in ["fondi", "az1", "az2", "az3"]:
        C.D[n] = C.carica(n)
        C.D[n]["R"] = np.zeros_like(C.D[n]["R"])
        print(n, "giorni x titoli", C.D[n]["M"].shape, flush=True)
    C.scalda()
    pool = mp.get_context("fork").Pool(C.PROCESSI)
    for n, quante in (("fondi", 2000), ("az1", 400), ("az2", 400), ("az3", 400)):
        gr = m.Grammatica(n != "fondi")
        rng = np.random.default_rng(123)
        alberi = [gr.nuova(rng, pieno=i % 2 == 0) for i in range(quante)]
        t0 = time.time()
        C.valuta_molte(pool, n, 0, alberi)
        s = time.time() - t0
        print(n, quante, "formule in", round(s, 1), "s; per formula", round(1000 * s / quante, 1), "ms; nodi medi", round(np.mean([m.nodi(a) for a in alberi]), 1), flush=True)
    pool.close()
    pool.join()
