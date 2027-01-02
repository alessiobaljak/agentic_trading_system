"""Ricerca 12: il profilo imparato, senza decisione, sul prezzo vero alle 11:00 e a un'altra ora; quanto cambia fra cambio BCE e prezzo eseguibile."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import modello as mo
G = mo.lavorativi(); cas = mo.casella(G); COP = "EURSEK EURNOK EURPLN EURHUF EURCZK USDTRY USDZAR USDMXN USDSGD".split(); z, _ = mo.unita(COP, G); anni = range(2016, 2021); gi = {d: i for i, d in enumerate(G)}; q = {}
for ora in (3, 9, 11):
    L = lab(ora); vg = volat(L)[COP]
    for n, nu in {"n1": [1], "n3": [1, 1, 1], "n5": [1, 1, 1, 1, 1], "n7": [1] * 7}.items():
        mu = mo.profilo(z, cas, 22, anni, nu, 0); W = pd.DataFrame(0.0, L.g, COP)
        for sposta in (0, 1):
            for d in L.g[L.g >= "2016-01-04"]: W.loc[d] = mu[d.year][cas[gi[d] + sposta]]
            w = W * 20 / vg * .0062
            r, lo, nt, sp = L.conto(w, pezzi=True); q[f"ora{ora} {n} sposta{sposta}"] = {**{p: round(lo[p].mean() / lo[p].std() * 16.12, 2) for p in COP}, "CE": round(lo[COP[2:5]].sum(axis=1).pipe(lambda x: x.mean() / x.std() * 16.12), 2), "tot": round(lo.sum(axis=1).pipe(lambda x: x.mean() / x.std() * 16.12), 2), "netto": stat(r)["sh"], "leva": round(w.abs().sum(axis=1).mean(), 1)}
print(pd.DataFrame(q).T.to_string())
