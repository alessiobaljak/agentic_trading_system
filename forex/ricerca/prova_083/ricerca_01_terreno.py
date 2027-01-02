"""Ricerca 1: il terreno. Ogni coppia tenuta ferma, per verso, prezzo e interessi; varianza a piu' giorni."""
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_083.lab import Lab, stat
L = Lab(); r = {}
for p in TUTTE:
    W = pd.DataFrame(0.0, L.g, [p]); W[p] = 1.0; a, lo, nt, sp = L.conto(W, pezzi=True); b = L.conto(-W)
    F = L.F.loc["2016":, p].fillna(0); v1 = F.var(); vr = {k: round(F.rolling(k).sum().var() / k / v1, 2) for k in (5, 20, 60)}
    y = F.groupby(F.index.year).sum() * 100; i = nt[p].groupby(nt.index.year).sum().mean() * 100; j = L.NS.loc["2016":, p].groupby(lambda x: x.year).sum().mean() * 100
    r[p] = {**{k: round(z, 1) for k, z in y.items()}, "intL": round(i, 2), "intS": round(j, 2), "vol": round(F.std() * 1612, 1), "shL": stat(a)["sh"], "shS": stat(b)["sh"], **{f"vr{k}": z for k, z in vr.items()}, "manca": int((~L.ok.loc["2016":, p]).sum())}
print(pd.DataFrame(r).T.to_string())
