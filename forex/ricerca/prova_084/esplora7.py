"""Quali ore tornano indietro? Ogni movimento di un'ora (o due) contro il rendimento da X a Y; 28 coppie, t sul giorno. Anche per le valute contro il dollaro."""
from __future__ import annotations
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_084.base import TMP
from forex.ricerca.prova_084.esplora2 import G
from forex.ricerca.prova_084.esplora4 import idx, prendi, E, C, GG, ANNI

H8 = PRINCIPALI + INCROCI; J = [TUTTE.index(c) for c in H8]


def segn(ia, i0, taglio=3):
    r = prendi(C, i0, J) - prendi(C, ia, J); v = np.sqrt(pd.DataFrame(r ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); return np.clip(r / v, -taglio, taglio)


def riga(z, y):
    p = z * y; x = np.nansum(p, 1); n = np.nansum(np.abs(z) * np.isfinite(y)); return 1e4 * x.sum() / n, x.mean() / x.std() * np.sqrt(len(x)), [1e4 * x[ANNI == a].sum() / max(1e-9, np.nansum((np.abs(z) * np.isfinite(y))[ANNI == a])) for a in range(2016, 2021)]


if __name__ == "__main__":
    righe = []
    for en in (19, 21, 0, 3):
        i0 = idx(en)
        for us, piu in ((3, 0), (8, 0), (11, 0), (15, 0), (15, 1)):
            if piu == 0 and (us - 17) % 24 <= (en - 17) % 24: continue
            y = np.clip(prendi(E, idx(us, piu), J) - prendi(E, i0, J), -.04, .04); k = (en - 17) % 24
            for h in range(-9, k):
                a = (17 + h) % 24; z = segn(idx(a, -1 if h < 0 else 0), idx((a + 1) % 24, -1 if h + 1 < 0 else 0)); pb, t, an = riga(z, y); righe.append((en, f"{us}+{piu}", a, round(pb, 2), round(t, 1)))
    d = pd.DataFrame(righe, columns=["entra", "esce", "ora", "pb", "t"]); d["v"] = d.pb.astype(str) + "/" + d.t.astype(str)
    for en, q in d.groupby("entra", sort=False): print("entra", en); print(q.pivot_table(index="esce", columns="ora", values="v", aggfunc="first", sort=False).to_string())
