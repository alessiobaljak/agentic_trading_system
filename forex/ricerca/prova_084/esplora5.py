"""Tutte le ore: dopo un movimento grande (finestra w che finisce all'ora X) conviene seguire o andare contro? 28 coppie, spese vere, soglie diverse. Anche su dati mescolati."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI
from forex.ricerca.prova_084.base import TMP
from forex.ricerca.prova_084.esplora2 import posti, G, E

C, D, S = (np.load(TMP / f"{x}.npy") for x in "CDS")
P = posti(range(2016, 2021)); K = np.where(np.isfinite(P.to_numpy()), P.to_numpy(), 0).astype(int); OK = np.isfinite(P.to_numpy()); YY = P.index.year.to_numpy(); N = len(G)
FIN = (1, 2, 4, 8, 12, 24, 48, 120); DUR = (1, 2, 4, 8, 12, 16, 20, 24, 48, 120); SO = (0.5, 1, 1.5, 2, 2.5)


def scan(J, mescola=0, seme=0):
    rng = np.random.default_rng(seme); e, c_, d_, s_ = (x[:, J] for x in (E, C, D, S)); out = []
    for w in FIN:
        b = np.maximum(K - 12 * w, 0); r = c_[K] - c_[b]; r[(K - 12 * w < 0) | ~OK] = np.nan
        vol = np.sqrt(pd.DataFrame((r ** 2).reshape(len(P), -1)).rolling(60, min_periods=20).mean().shift(1).to_numpy()).reshape(r.shape); z = r / vol
        if mescola: z = np.roll(z, int(rng.integers(100, len(P) - 100)), 0)
        for h in DUR:
            f = np.minimum(K + 12 * h, N - 1); y = np.exp(e[f] - e[K]) - 1; y[~OK | (K + 12 * h >= N)] = np.nan
            da, sa, db, sb = d_[K], s_[K], d_[f], s_[f]
            for so in SO:
                p = np.sign(z) * (np.abs(z) > so); va = np.isfinite(y) & np.isfinite(p); p = np.where(va, p, 0); g = np.where(va, p * np.nan_to_num(y), 0).sum(2)
                cs, cc = (np.where(p > 0, da, db) + sa + sb) * np.abs(p), (np.where(p < 0, da, db) + sa + sb) * np.abs(p); n = np.abs(p).sum((0, 2))
                for v, cst in ((1, cs.sum(2)), (-1, cc.sum(2))):
                    x = v * g - cst; t = x.mean(0) / x.std(0) * np.sqrt(len(x) / max(1, h / 24)); ann = np.stack([x[YY == a].sum(0) for a in range(2016, 2021)])
                    for q in range(24): out.append((w, q, h, so, v, n[q], t[q], 1e4 * v * g[:, q].sum() / max(n[q], 1), 1e4 * cst[:, q].sum() / max(n[q], 1), (ann[:, q] > 0).sum(), *np.round(100 * ann[:, q] / len(J), 1)))
    return pd.DataFrame(out, columns=["fin", "ora", "dur", "soglia", "verso", "n", "t", "lordo", "spesa", "anni", *map(str, range(2016, 2021))])


if __name__ == "__main__":
    gr = {"g8": PRINCIPALI + INCROCI, "nord": [c for c in SCANDINAVE if "DKK" not in c], "emer": [c for c in EMERGENTI if "TRY" not in c]}
    for nome, cc in gr.items():
        J = [TUTTE.index(c) for c in cc]; d = scan(J); d["netto"] = d.lordo - d.spesa; m = scan(J, 1, 1); d.to_csv(TMP / f"esplora5_{nome}.csv", index=False)
        f = lambda q: [int((q.t > s).sum()) for s in (1.5, 2, 2.5, 3)] + [int((q.anni == 5).sum())]
        print(nome, len(d), "t netto oltre 1.5,2,2.5,3; cinque anni su cinque: vero", f(d), "mescolato", f(m)); d = d[d.n > 300]
        print(d.sort_values("t", ascending=False).drop_duplicates(["ora", "verso", "fin"]).head(14).round(2).to_string(index=False))
