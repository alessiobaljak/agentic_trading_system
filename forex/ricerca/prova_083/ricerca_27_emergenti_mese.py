"""Ricerca 27: rand, peso e lira dentro il mese (deboli nei primi nove giorni, forti dopo?), contro dollaro e contro dollaro australiano/canadese; conto lungo dal 1999 e vicini della finestra."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
COP = "USDZAR USDMXN USDTRY AUDUSD USDCAD USDPLN USDHUF USDSGD USDSEK USDNOK".split(); Q = Lungo(COP, "1999-06-01"); g = Q.g
s = pd.Series(1, Q.G); m = [Q.G.year, Q.G.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1; da, fi = da.reindex(g), fi.reindex(g)
def tra(a, b):                                         # si tiene dal cambio del giorno a a quello del giorno b (giorni dall'inizio, 0 = ultimo del mese prima)
    k = da >= a; k &= da < b
    if a <= 0: k |= fi >= a - 1 + (0 if a <= 0 else 1)
    return k
def segno(a, b, corto=-1.0, lungo=1.0): x = pd.Series(lungo, g); x[tra(a, b)] = corto; return x
def W(x, cop, cop2=None, peso=.10):
    w = pd.DataFrame(0.0, g, COP); w[cop] = -x * peso / 16.12 / Q.v[cop]
    if cop2: w[cop2] = (w[cop].abs() * np.sign(x) * (-1 if cop2 == "AUDUSD" else 1))
    return w.fillna(0)
def rr(W_, anni=((1999, 2007), (2008, 2015), (2016, 2020))):
    n, l, lev = Q.conto(W_); y = n.groupby(n.index.year).sum() * 100; return {"lordo": sh(l), "netto": sh(n), **{f"n{a}": sh(n[str(a):str(b)]) for a, b in anni}, **{f"l{a}": sh(l[str(a):str(b)]) for a, b in anni}, **{str(a): round(v) for a, v in y.loc[2008:].items()}}
o = {}
for p in ("USDZAR", "USDMXN", "USDTRY", "USDPLN", "USDHUF", "USDSGD"):
    o[f"{p} 1-9 corto/lungo"] = rr(W(segno(1, 9), p)); o[f"{p} solo lungo fuori"] = rr(W(segno(1, 9, 0), p)); o[f"{p} solo corto 1-9"] = rr(W(segno(1, 9, -1, 0), p))
for a, b in ((0, 8), (1, 7), (1, 8), (1, 9), (1, 10), (2, 9), (2, 10), (3, 10), (1, 12)): o[f"ZAR/AUD {a}-{b}"] = rr(W(segno(a, b), "USDZAR", "AUDUSD"))
o["ZAR/AUD solo corto 1-9"] = rr(W(segno(1, 9, -1, 0), "USDZAR", "AUDUSD")); o["ZAR/AUD solo lungo"] = rr(W(segno(1, 9, 0), "USDZAR", "AUDUSD")); o["ZAR/CAD 1-9"] = rr(W(segno(1, 9), "USDZAR", "USDCAD")); o["MXN/CAD 1-9"] = rr(W(segno(1, 9), "USDMXN", "USDCAD")); o["TRY/AUD 1-9"] = rr(W(segno(1, 9), "USDTRY", "AUDUSD")); o["SEK 1-9"] = rr(W(segno(1, 9), "USDSEK")); o["NOK 1-9"] = rr(W(segno(1, 9), "USDNOK"))
print(pd.DataFrame(o).T.to_string())
