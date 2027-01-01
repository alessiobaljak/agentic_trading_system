"""Prova 039: tagliando i minuti a una data, i segnali di prima non devono cambiare. python3 -m forex.ricerca.prova_039.controllo_futuro"""
import pandas as pd
from forex.ricerca.prova_039 import prova_039 as p

if __name__ == "__main__":
    q = p.carica("AUDNZD")
    taglio = pd.Timestamp("2021-06-16")
    corto = {k: (v[q["spostato"] < taglio] if k in ("o", "h", "l", "c", "spostato") else v) for k, v in q.items()}
    for passo in (1, 4):
        a, b = (p.segnali(p.candele(x, passo), passo) for x in (q, corto))
        a = a[a["inizio3"] < b["inizio3"].max() + pd.Timedelta(hours=1)].reset_index(drop=True)
        print(passo, "ore: segnali", len(b), "uguali:", a.equals(b))
