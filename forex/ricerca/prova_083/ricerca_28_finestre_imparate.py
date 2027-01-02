"""Ricerca 28: finestre dentro il mese scelte ogni anno solo col passato (t del netto sopra una soglia), provate l'anno dopo, conto lungo."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
DUE = {"ZARAUD": ("USDZAR", "AUDUSD", 1), "ZARCAD": ("USDZAR", "USDCAD", -1), "TRYAUD": ("USDTRY", "AUDUSD", 1), "MXNCAD": ("USDMXN", "USDCAD", -1), "NOKSEK": ("EURNOK", "EURSEK", -1), "PLNHUF": ("EURPLN", "EURHUF", -1), "SGDAUD": ("USDSGD", "AUDUSD", 1)}
UNA = "USDSEK USDNOK USDPLN USDHUF USDCZK USDTRY USDZAR USDMXN USDSGD EURSEK EURNOK EURPLN EURHUF EURCZK".split()
COP = sorted(set(UNA) | {"AUDUSD", "USDCAD"}); Q = Lungo(COP, "1999-06-01"); g = Q.g; cas = Q.cas[Q.pos]
B = {p: pd.DataFrame({p: .10 / 16.12 / Q.v[p]}) for p in UNA}
for n, (a, b, s) in DUE.items(): w = .07 / 16.12 / Q.v[a]; B[n] = pd.DataFrame({a: w, b: s * w})      # comprato di dollari contro l'emergente, coperto
nomi = list(B); R1 = pd.DataFrame({n: (w * Q.R[list(w)]).sum(axis=1, min_count=len(w.columns)) for n, w in B.items()}).shift(0); C1 = pd.DataFrame({n: (w * Q.c[list(w)]).sum(axis=1) * 2 for n, w in B.items()}); M1 = pd.DataFrame({n: (w * Q.m[list(w)]).sum(axis=1) for n, w in B.items()})
# R1 del giorno d = rendimento dal cambio di d-1 a d con pesi noti a d-1
R1 = pd.DataFrame({n: (B[n].shift(1) * Q.R[list(B[n])]).sum(axis=1, min_count=len(B[n].columns)) for n in B}); mese = (g.year * 12 + g.month) - 1
fin = [(a, k) for a in range(22) for k in range(3, 13)]
# giro = mese in cui la finestra comincia
def tabella_finestra(a, k):
    idx = [(a + j) % 22 for j in range(k)]; m = np.isin(cas, idx); giro = np.where(cas < a, mese - 1, mese) if a + k > 22 else mese; x = R1[m]; gi = giro[m]; s = x.groupby(gi).sum(min_count=1); c = C1[m].groupby(gi).mean() + M1[m].groupby(gi).sum(); return s, c
T = {f: tabella_finestra(*f) for f in fin}; anni = range(2006, 2021)
def impara(soglia, ult=None, per_coppia=3):
    W = {p: pd.DataFrame(0.0, g, COP) for p in nomi}; scelte = []
    for y in anni:
        for lato in (1, -1):
            tt = {}
            for f, (s, c) in T.items():
                ya = s.index // 12; k = (ya < y) & ((ya >= y - ult) if ult else True); n = lato * s[k] - c[k]; tt[f] = (n.mean() / n.std() * np.sqrt(n.count())).where(n.count() >= 60)
            t = pd.DataFrame(tt).T
            for p in nomi:
                best = t[p].dropna().sort_values(ascending=False); best = best[best > soglia].head(per_coppia)
                for f, v in best.items():
                    idx = [(f[0] + j) % 22 for j in range(f[1])]; prima = np.isin(np.append(cas[1:], -1), idx) & (g.year == y)      # tenuto dal giorno prima della casella
                    for q in B[p]: W[p].loc[prima, q] += lato * B[p][q][prima] / len(best)
                if len(best): scelte.append((y, p, lato, *best.index[0], round(best.iloc[0], 1)))
    return W, scelte
for soglia, ult in ((1.5, None), (2.0, None), (2.5, None), (2.0, 10)):
    W, sc = impara(soglia, ult); o = {}
    for p in nomi:
        n, l, lev = Q.conto(W[p]); n = n["2006":]; o[p] = {"attivo": round((W[p].loc["2006":].abs().sum(axis=1) > 0).mean(), 2), "lordo": sh(l["2006":]), "netto": sh(n), "06-10": sh(n["2006":"2010"]), "11-15": sh(n["2011":"2015"]), "16-20": sh(n["2016":"2020"])}
    for nome, gr in {"TUTTE": nomi, "UNA": UNA, "DUE": list(DUE)}.items():
        n, l, lev = Q.conto(sum(W[p] for p in gr) / 3); n = n["2006":]; o[nome] = {"attivo": round(lev["2006":].mean(), 2), "lordo": sh(l["2006":]), "netto": sh(n), "06-10": sh(n["2006":"2010"]), "11-15": sh(n["2011":"2015"]), "16-20": sh(n["2016":"2020"]), **{str(a): round(v * 100, 1) for a, v in n.groupby(n.index.year).sum().items()}}
    print("soglia", soglia, ult); print(pd.DataFrame(o).T.to_string())
print([x for x in sc if x[0] == 2020])
