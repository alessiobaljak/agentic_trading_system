"""Il solo prezzo, tutte le coppie insieme: rendimento passato (finestra) all'ora X -> rendimento dopo, medio del gruppo, lordo e al netto delle spese, con il t sul giorno."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI
from forex.ricerca.prova_084.base import TMP
from forex.ricerca.prova_084.esplora2 import posti, G, E

C = np.load(TMP / "C.npy"); D = np.load(TMP / "D.npy"); S = np.load(TMP / "S.npy")
GR = {"principali": PRINCIPALI, "incroci": INCROCI, "scandinave": [c for c in SCANDINAVE if "DKK" not in c], "emergenti": [c for c in EMERGENTI if "TRY" not in c]}
DUR = (1, 2, 4, 8, 12, 24, 72, 120); FIN = (1, 2, 4, 8, 24, 72, 120, 240, 480)

if __name__ == "__main__":
    anni = range(2016, 2021); P = posti(anni); i = P.to_numpy(); ok = np.isfinite(i); k = np.where(ok, i, 0).astype(int); n = len(G); yy = P.index.year.to_numpy(); tutte = []
    for gr, cc in GR.items():
        J = [TUTTE.index(c) for c in cc]; e, c_, d_, s_ = (x[:, J] for x in (E, C, D, S))
        sp = d_[k] + 2 * s_[k]
        for w in FIN:
            b = np.maximum(k - 12 * w, 0); r = c_[k] - c_[b]; r[(k - 12 * w < 0) | ~ok] = np.nan
            vol = np.sqrt(pd.DataFrame((r ** 2).reshape(len(P), -1)).rolling(60, min_periods=20).mean().shift(1).to_numpy()).reshape(r.shape); z = np.clip(r / vol, -2, 2)
            for h in DUR:
                f = np.minimum(k + 12 * h, n - 1); y = np.clip(e[f] - e[k], -.05, .05); y[~ok | (k + 12 * h >= n)] = np.nan
                p = z * y; a = np.abs(z); va = np.isfinite(p); p = np.where(va, p, 0); a = np.where(va, a, 0); cst = np.where(va, a * sp, 0)
                for q in range(24):
                    x = p[:, q].sum(1); w_ = a[:, q].sum(); 
                    if w_ == 0: continue
                    t = x.mean() / x.std() * np.sqrt(len(x) / max(1, h / 24)); tutte.append((gr, w, q, h, t, 1e4 * x.sum() / w_, 1e4 * cst[:, q].sum() / w_, *[1e4 * x[yy == y_].sum() / max(a[yy == y_, q].sum(), 1e-9) for y_ in anni]))
    d = pd.DataFrame(tutte, columns=["gruppo", "fin", "ora", "dur", "t", "lordo", "spesa", *map(str, anni)]); d["netto"] = d.lordo.abs() - d.spesa; d.to_csv(TMP / "esplora3.csv", index=False)
    print("quota |t|>2,3,4", [round((d.t.abs() > s).mean() * 100, 2) for s in (2, 3, 4)])
    print(d.sort_values("t", key=abs, ascending=False).groupby("gruppo").head(10).round(2).to_string(index=False)); print("migliori al netto"); print(d[d.t.abs() > 2.5].sort_values("netto", ascending=False).groupby("gruppo").head(7).round(2).to_string(index=False))
