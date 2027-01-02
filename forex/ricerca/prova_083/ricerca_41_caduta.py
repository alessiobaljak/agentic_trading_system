"""Ricerca 41: vendere l'emergente quando e' gia' caduto (20 giorni oltre una soglia), conto lungo senza interessi e conto vero 2016-2020 con gli interessi, valuta per valuta."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
from forex.ricerca.prova_083.comune import lab, tabella, volat
COP = ["USDTRY", "USDZAR", "USDMXN", "USDPLN", "USDHUF", "USDSEK", "USDNOK", "USDSGD"]; Q = Lungo(COP, "2003-01-01"); g = Q.g; zz = Q.z.fillna(0); L = lab(9); a, b = {}, {}
lc = np.log(L.C); vl = volat(L)
def stato(m, so, h):                                  # entra quando m > so, resta h giorni (rinnovabile)
    e = (m > so).astype(float); return e.rolling(h, min_periods=1).max()
for p in COP[:5]:
    for k, so, h in ((20, 1.5, 10), (20, 1.0, 10), (20, 1.5, 20), (10, 1.5, 10), (40, 1.5, 10)):
        m = (zz[p].rolling(k).sum() / np.sqrt(k)).shift(1); w = stato(m, so, h) * .10 / 16.12 / Q.v[p]; a[f"{p} {k} {so} {h}"] = pd.DataFrame({p: w}); mv = ((lc[p] - lc[p].shift(k)).shift(1) / vl[p] / np.sqrt(k)); b[f"{p} {k} {so} {h}"] = pd.DataFrame({p: stato(mv, so, h) * .10 / 16.12 / vl[p]})
print(righe(Q, a)); print(tabella(L, b))
