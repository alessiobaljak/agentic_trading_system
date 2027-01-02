"""I conteggi della sezione 5, prima di ogni rendimento. Nessun prezzo degli ordini."""
from __future__ import annotations
import time
import warnings
import numpy as np
import pandas as pd
from forex.ricerca.prova_085.segnali import NOMI, carica, segnali

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    t0 = time.time()
    d = carica()
    gg, P, I, S, casi = segnali(d, dettagli=True)
    print("secondi", round(time.time() - t0, 1), "giorni", len(gg), int((gg >= "2016-01-01").sum()))
    dal = pd.Timestamp("2016-01-01")
    for n in ["A1", "A2", "A3"]:
        x = pd.DataFrame(casi[n], columns=["G", "modo", "v"])
        x = x[x.G >= dal]
        att = x[x.v != 0]
        print(n, "eventi", len(x), "attivi", len(att), "su", int((att.v > 0).sum()), "giu", int((att.v < 0).sum()), "modi", x.modo.value_counts().to_dict(),
              "per anno", att.G.dt.year.value_counts().reindex(range(2016, 2025), fill_value=0).tolist())
    g4 = pd.Series(casi["D_giorni"], index=pd.DatetimeIndex(__import__("forex.ricerca.prova_085.segnali", fromlist=["x"]).calendario()))
    con = pd.Series(1.0, index=g4.index).where(g4.index.isin(casi["A4"]), 0.0)
    print("A4 giorni con dato", int(con[dal:].sum()), "quota con dato negli ultimi 5", round(float(con.rolling(5).max()[dal:].mean()), 3))
    n = d["norges"].copy()
    n["diff"] = n.q.diff()
    m = n[(n.anno >= 2016)]
    print("D1 mesi con cifra cambiata", int((m["diff"] != 0).sum()), "per anno", m[m["diff"] != 0].anno.value_counts().sort_index().tolist())
    mask = gg >= dal
    for nome in ["D1", "D2", "D3", "D4"]:
        a = I[NOMI.index(nome), mask] != 0
        print(nome, "finestre", int((a & ~np.r_[False, a[:-1]]).sum()), "giorni", int(a.sum()), end="; ")
    print()
    print("quota giorni attivi 2016-2024:", {n: round(float((np.abs(P[k, mask]).sum(1) > 0).mean()), 2) for k, n in enumerate(NOMI)})
    primo = {n: str(gg[np.argmax(np.abs(P[k]).sum(1) > 0)].date()) for k, n in enumerate(NOMI)}
    print("primo giorno attivo:", primo)
