"""Ricerca 26: sorprese + ciclo della Fed sul conto vero 2016-2020 (11:00 di New York, tutte le spese, interessi veri); panieri, conferma del prezzo, ora di esecuzione, riunioni programmate."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import modello as mo, sorprese as so
c = so.eventi(); GG = mo.lavorativi(); GG = GG[GG >= "2007-01-01"]; est = c.Currency != "USD"; cr = c.tipo == "cresc"
u = ar.riunioni(); FED = pd.DatetimeIndex(sorted(u[u.banca == "FED"].data))
def norm(s, k=2.5): return (s / s.rolling(750, min_periods=200).std()).clip(-k, k)
D = so.per_giorno(c, GG[GG <= ar.FINE], est & cr)
def F(h): return norm(D.ewm(halflife=h).sum()).shift(1)                                    # fino ai dati usciti ieri
def ciclo(fin, g, fed=FED):
    s = pd.Series(0.0, g); i = GG.searchsorted(fed); pos = pd.Series(np.arange(len(GG)), GG)
    for a, b, w in fin[::-1]:
        for k in i:
            x = GG[max(0, k + a - 1):k + b]; x = x[x.isin(g)]; s[x] = w
    return s
def paniere(L, s, cop, meta=.10, fascia=.25, cov=90, tetto=5.0):
    """s[d] = unita' di valuta estera contro dollaro da tenere dalle 11 di d alle 11 di d+1."""
    v = volat(L)[cop]; sg = pd.Series({p: 1.0 if p in ("EURUSD", "AUDUSD") else -1.0 for p in cop}); b = sg / v / 161.2; r = ritorni(L)[cop]; rb = (b * r).sum(axis=1); vb = (np.sqrt((rb ** 2).ewm(span=cov, min_periods=30).mean()) * 16.12).shift(1); x = s.reindex(L.g).fillna(0).to_numpy(); y = np.zeros(len(x))
    for i in range(1, len(x)): y[i] = x[i] if abs(x[i] - y[i - 1]) > fascia or (x[i] == 0) else y[i - 1]
    w = b.mul(pd.Series(y, L.g) * meta / vb, axis=0); k = w.abs().sum(axis=1); return w.mul((tetto / k).clip(upper=1), axis=0)
def tend(L, k, cop):
    p = (-ritorni(L)[cop] / volat(L)[cop]).mean(axis=1); p = p / p.rolling(250, min_periods=60).std(); return (p.rolling(k).sum() / np.sqrt(k)).shift(1).fillna(0)
SEI = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split(); Q4 = ["USDSEK", "USDNOK", "USDPLN", "USDZAR"]; Q3 = ["USDSEK", "USDNOK", "USDZAR"]
if __name__ == "__main__":
    L = lab(); q = {}; f = F(60).reindex(L.g); C = ciclo([(2, 8, -1)], L.g); FC = ar.calendario_economico(); fed2 = pd.DatetimeIndex(sorted(set(FC[(FC.Currency == "USD") & FC.Event.str.contains("^Federal Funds Rate", regex=True)].giorno)))
    for n, b in {"SEI": SEI, "Q4": Q4, "Q3": Q3, "SEI+2": SEI + ["EURUSD", "AUDUSD"]}.items(): q[f"F {n}"] = paniere(L, f, b); q[f"C {n}"] = paniere(L, C, b, .15); q[f"F+1.5C {n}"] = paniere(L, f + 1.5 * C, b)
    q["C tutte le riunioni"] = paniere(L, ciclo([(2, 8, -1)], L.g, fed2), SEI, .15)
    for k in ((20,), (40,), (60,), (20, 40, 60)):
        t = sum(np.sign(tend(L, j, SEI)) for j in k) / len(k); h = f * (1 + np.sign(f) * t); q[f"conferma {k}+1.5C"] = paniere(L, h + 1.5 * C, SEI); q[f"conferma {k}"] = paniere(L, h, SEI); q[f"conferma {k}+1.5C Q4"] = paniere(L, h + 1.5 * C, Q4)
    for h in (20, 40, 90): q[f"F{h}+1.5C"] = paniere(L, F(h).reindex(L.g) + 1.5 * C, SEI)
    print(tabella(L, q))
