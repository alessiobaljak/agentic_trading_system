"""Domanda fatta dopo i risultati (sessione principale, 2 gennaio 2027): quante regole del gruppo, candele di 1 giorno e di 4 ore, chiudono in guadagno in tutti e nove gli anni,
e quante lo farebbero per caso con i segnali ruotati (stessa rotazione della sezione 10)? Non decide. Scrive nove_anni.csv.
Uso: NUMBA_NUM_THREADS=2 PYTHONPATH=. python3 -m forex.ricerca.prova_044.nove_anni [rotazioni]"""
import sys
import time
import numpy as np
import pandas as pd
from forex.ricerca.prova_044 import base, motore as mt


def conta(w: int) -> dict:
    out = {"settimane": w, "tutti_i_nove_anni": 0, "t_piu_alto_fra_loro": np.nan, "t_piu_alto_di_tutte": -9.0}
    for d in ("1g", "4h"):
        x = np.zeros((mt.NR, mt.N), np.float32)
        for c in base.GRUPPO28: mt.corri(c, d, mt.REGOLE, mt.compatti(c, d, w), w=3 / 28, serie=x)
        s, k = mt.per_anno(x, range(9)); ok = (s > 0).all(axis=1) & (k > 0).all(axis=1); t = mt.sharpe_t(x)[1]
        out["tutti_i_nove_anni"] += int(ok.sum()); out["t_piu_alto_di_tutte"] = max(out["t_piu_alto_di_tutte"], float(t.max()))
        if ok.any(): out["t_piu_alto_fra_loro"] = float(np.nanmax([out["t_piu_alto_fra_loro"], t[ok].max()]))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]); w = np.random.default_rng(44).permutation(np.arange(26, base.SETTIMANE - 26 + 1))[:n]; r = []
    for i, k in enumerate([0, *w]):
        t0 = time.time(); r.append({"caso": i > 0, **conta(int(k)), "secondi": round(time.time() - t0, 1)}); pd.DataFrame(r).to_csv(base.QUI / "nove_anni.csv", index=False, float_format="%.3f")
        print(r[-1], flush=True)
