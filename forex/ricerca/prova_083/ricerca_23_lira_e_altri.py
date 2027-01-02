"""Ricerca 23: la lira turca (tendenza, solo lunga, solo corta, con interesse piu' caro) e gli altri emergenti sul conto vero 2016-2020; reazione del giorno della Fed e giorni dopo."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.comune import *
L = lab(); lc = np.log(L.C); v = volat(L); q = {}
def una(p, s, tetto=1.5): return pd.DataFrame({p: (s * .10 / 16.12 / v[p]).clip(-tetto, tetto)})
for p in ("USDTRY", "EURTRY", "USDZAR", "USDMXN"):
    for k in (5, 10, 20, 40, 60):
        m = ((lc[p] - lc[p].shift(k)).shift(1) / v[p] / np.sqrt(k)); q[f"{p} t{k}"] = una(p, np.sign(m)); q[f"{p} t{k} corto coppia"] = una(p, -(m < 0).astype(float)); q[f"{p} t{k} lungo coppia"] = una(p, (m > 0).astype(float))
o = pd.DataFrame({k: esito(L, w) for k, w in q.items()}).T
ex = {k: round(stat(L.conto(w) - (w.clip(lower=0).sum(axis=1).shift(1).reindex(L.conto(w).index).fillna(0) * .20 / 260))["sh"], 2) for k, w in q.items() if "TRY" in k}; o["sh_piu20"] = pd.Series(ex); print(o.to_string())
