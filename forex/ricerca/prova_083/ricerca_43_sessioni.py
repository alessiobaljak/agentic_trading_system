"""Ricerca 43: la spinta accumulata in una parte della giornata (Asia, Europa, pomeriggio americano) dice dove va la valuta nei giorni dopo? Anche ampiezza dei giorni, code, chiusura rispetto al massimo; 2013-2016 contro 2017-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.base import pannello
from forex.ricerca.prova_083.comune import *
L = lab(9); g = L.g; v = volat(L); ses = {"asia": (17, 2), "europa": (2, 9), "mattina": (9, 12), "sera": (12, 17)}
GR = {"SC": SC[:2], "SCusd": SC[2:], "CE": CE[:3], "CEusd": CE[3:], "EM": ["USDMXN", "USDZAR"], "TRY": ["USDTRY"], "SGD": ["USDSGD"], "G10": "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD EURGBP EURJPY EURCHF".split()}
ALL = sum(GR.values(), []); Ses = {s: {} for s in ses}; extra = {}
for p in ALL:
    d = pannello(p); c = np.log(d.c.unstack("h").reindex(g)); o = np.log(d.o.unstack("h").reindex(g)); oo = {h: o[h] for h in range(24)}
    ch = c[[h for h in range(17, 24)] + list(range(0, 17))].ffill(axis=1); ap = pd.Series(ch[16]).shift(1)
    px = {17: ap, 2: ch[1], 9: ch[8], 12: ch[11], "fine": ch[16]}
    Ses["asia"][p] = px[2] - px[17]; Ses["europa"][p] = px[9] - px[2]; Ses["mattina"][p] = px[12] - px[9]; Ses["sera"][p] = px["fine"] - px[12]
F = {p: (L.F[p] / v[p]).clip(-6, 6) for p in ALL}; righe = []
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
SEG = {}
for s in ses:
    X = pd.DataFrame(Ses[s]); X = X / X.rolling(120, min_periods=40).std().shift(1)
    for k in (3, 10, 20, 60): SEG[f"{s}_{k}"] = (X.rolling(k).sum().shift(1) / np.sqrt(k)).clip(-2.5, 2.5)
hi, lo, cc = np.log(L.Hi[ALL]), np.log(L.Lo[ALL]), np.log(L.C[ALL]); pos = ((cc - lo) / (hi - lo).clip(lower=1e-5) - .5) * 2
for k in (3, 10, 20): SEG[f"posizione_{k}"] = pos.rolling(k).mean().shift(1) * np.sqrt(k) * 1.5
r = cc.diff(); 
for k in (20, 60): SEG[f"asimmetria_{k}"] = r.rolling(k).skew().shift(1).clip(-2, 2); SEG[f"mediana_meno_media_{k}"] = ((r.rolling(k).median() - r.rolling(k).mean()) / r.rolling(k).std()).shift(1).clip(-.4, .4) * 5; SEG[f"massimo_{k}"] = (r.rolling(k).max() + r.rolling(k).min()).shift(1).div(v[ALL]).clip(-3, 3)
for n, S in SEG.items():
    for H in (3, 10):
        W = S.rolling(H).mean(); pn = pd.DataFrame({p: W[p] * F[p] for p in ALL}).loc["2013-06":]; x = {gr: pn[c].mean(axis=1) for gr, c in GR.items()}; righe.append({"seg": n, "H": H, **{gr: sh(y) for gr, y in x.items()}, **{gr + "13": sh(y[:"2016"]) for gr, y in x.items() if gr != "G10"}, **{gr + "17": sh(y["2017":]) for gr, y in x.items() if gr != "G10"}})
print(pd.DataFrame(righe).to_string())
