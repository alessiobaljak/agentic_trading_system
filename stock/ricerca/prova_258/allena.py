"""Prova 258: un modello per (gruppo di semi, inizio del periodo), allenato sulle notti prima dell'inizio meno le ultime 5.
Salva le previsioni da quell'inizio alla fine dell'anno (file per file: se si interrompe riparte da dove era). I modelli non si salvano.
Uso: python3 -m stock.ricerca.prova_258.allena primi | tutti [processi]"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from stock.ricerca.prova_258 import comune as co
from stock.ricerca.prova_175 import prova as T

_C = {}


def dati():
    if not _C:
        _C["X"] = np.load(co.D / "tr_X.npy", mmap_mode="r")
        for k in ("t", "ok", "g"):
            _C[k] = np.load(co.D / f"tr_{k}.npy")
        _C["notti"] = np.unique(_C["g"])
        Z = pd.read_parquet(co.D / "righe.parquet", columns=["g"] + T.F)
        _C["zg"] = Z.g.to_numpy("datetime64[ns]")
        _C["zX"] = Z[T.F].to_numpy("float32")
    return _C


def nome(gruppo, s):
    return co.PRED / f"g{gruppo}_{s:%Y-%m}.parquet"


def un_modello(gruppo, s):
    from sklearn.ensemble import HistGradientBoostingRegressor
    f = nome(gruppo, s)
    if f.exists():
        return gruppo, s, "c'era"
    t0 = time.time()
    D = dati()
    s64 = np.datetime64(s, "ns")
    assert s <= co.FINE
    gt = D["notti"][D["notti"] < s64]
    r = (D["g"] < s64) & (D["g"] <= gt[-6]) & D["ok"]
    X = np.asarray(D["X"][r], dtype="float32")
    t = D["t"][r]
    ultima = D["g"][r].max()
    righe = int(r.sum())
    fine = np.datetime64(pd.Timestamp(s.year, 12, 31), "ns")
    ic = np.flatnonzero((D["zg"] >= s64) & (D["zg"] <= fine))
    Xp = D["zX"][ic]
    p = 0
    for seme in co.GRUPPI[gruppo]:
        m = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=seme).fit(X, t)
        p = p + m.predict(Xp)
    tmp = f.with_suffix(".tmp")
    pd.DataFrame({"i": ic, "p": p / 5}).to_parquet(tmp)
    f.with_suffix(".json").write_text(json.dumps({"gruppo": gruppo, "inizio": str(s.date()), "ultima_notte": str(pd.Timestamp(ultima).date()), "righe": righe, "secondi": round(time.time() - t0)}))
    tmp.rename(f)
    return gruppo, s, round(time.time() - t0)


def corri(lista, processi):
    t0 = time.time()
    with ProcessPoolExecutor(processi, max_tasks_per_child=8) as ex:
        F = [ex.submit(un_modello, g, s) for g, s in lista]
        for n, x in enumerate(as_completed(F), 1):
            g, s, sec = x.result()
            riga = f"{n}/{len(lista)} gruppo {g} periodo {s:%Y-%m} secondi {sec} trascorsi {round(time.time() - t0)}"
            with open(co.QUI / "avanzamento.txt", "a") as h:
                h.write(riga + "\n")


if __name__ == "__main__":
    processi = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    primi = [(1, pd.Timestamp(a, 1, 1)) for a in co.ANNI]
    corri(primi if sys.argv[1] == "primi" else co.lavori(), processi)
    print("fatto", sys.argv[1])
