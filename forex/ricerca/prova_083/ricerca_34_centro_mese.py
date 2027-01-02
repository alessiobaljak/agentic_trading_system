"""Ricerca 34: Europa centrale contro euro a cavallo della fine del mese, conto lungo dal 1999, finestre vicine, al netto."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
COP = "EURPLN EURHUF EURCZK USDSGD USDPLN USDHUF USDCZK".split(); Q = Lungo(COP, "1999-06-01"); g = Q.g; s = pd.Series(1, Q.G); m = [Q.G.year, Q.G.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1; da, fi = da.reindex(g), fi.reindex(g)
def tra(a, b):                                  # dal cambio del giorno a a quello del giorno b; 1 = primo del mese, -1 = ultimo
    k = (da < b) if b > 0 else (fi < b); k2 = (fi >= a) if a < 0 else (da >= a); return (k2 | k) if a < 0 < b else (k & k2)
def W(k, cop, x=-1.0, peso=.10): w = pd.DataFrame(0.0, g, COP); 
def pesi(k, cop, x=-1.0, tot=5.0):
    w = pd.DataFrame(0.0, g, COP); inv = 1 / Q.v[cop]; w[cop] = inv.div(inv.sum(axis=1), axis=0) * tot * x; return w.where(k, 0.0).fillna(0)
o = {}; CE = COP[:3]
for nome, cop in {"CE": CE, "PLN": CE[:1], "HUF": CE[1:2], "CZK": CE[2:3]}.items():
    for a, b in ((-3, 3), (-2, 2), (-2, 3), (-2, 4), (-2, 5), (-1, 3), (-1, 4), (-1, 5)) if nome == "CE" else ((-2, 4),):
        n, l, lev = Q.conto(pesi(tra(a, b), cop)); y = n.groupby(n.index.year).sum() * 100; o[f"{nome} {a}:{b}"] = {"lordo": sh(l), "netto": sh(n), **{f"n{u}": sh(n[u:v]) for u, v in (("1999", "2007"), ("2008", "2015"), ("2016", "2020"))}, "medio": round(y.mean(), 1), **{str(k)[2:]: round(v) for k, v in y.items()}}
for a, b in ((-7, -3), (-6, -2), (-6, -3)): n, l, lev = Q.conto(pesi(tra(a, b), CE, 1.0)); y = n.groupby(n.index.year).sum() * 100; o[f"CE corto {a}:{b}"] = {"lordo": sh(l), "netto": sh(n), **{f"n{u}": sh(n[u:v]) for u, v in (("1999", "2007"), ("2008", "2015"), ("2016", "2020"))}, "medio": round(y.mean(), 1), **{str(k)[2:]: round(v) for k, v in y.items()}}
for a, b in ((-4, -1), (-4, 1), (-5, -1), (-3, 1)): n, l, lev = Q.conto(pesi(tra(a, b), ["USDSGD"], -1.0, 3.0)); y = n.groupby(n.index.year).sum() * 100; o[f"SGD {a}:{b}"] = {"lordo": sh(l), "netto": sh(n), **{f"n{u}": sh(n[u:v]) for u, v in (("1999", "2007"), ("2008", "2015"), ("2016", "2020"))}, "medio": round(y.mean(), 1), **{str(k)[2:]: round(v) for k, v in y.items()}}
print(pd.DataFrame(o).T.to_string())
