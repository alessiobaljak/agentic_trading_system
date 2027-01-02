"""Un modello ad alberi sulla tavola (giorno, ora, coppia): quando un movimento torna indietro. Tutto girato nel verso dell'ultimo movimento di 4 ore. Un anno fuori alla volta (solo per capire, non una ricetta)."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_084.base import TMP, riassunto
from forex.ricerca.prova_084.esplora2 import G, E, posti

C, D, S = (np.load(TMP / f"{x}.npy") for x in "CDS"); H8 = PRINCIPALI + INCROCI; J = [TUTTE.index(c) for c in H8]
P = posti(range(2016, 2021)); K = np.where(np.isfinite(P.to_numpy()), P.to_numpy(), 0).astype(int); OK = np.isfinite(P.to_numpy()); N = len(G); GG = P.index; B = lambda x: pd.DataFrame(x.reshape(len(P), -1))


def z_prezzo(w, fine=0):
    b = np.maximum(K - 12 * (w + fine), 0); r = (C[np.maximum(K - 12 * fine, 0)][..., J] - C[b][..., J]).astype(float); r[(K - 12 * (w + fine) < 0) | ~OK] = np.nan; v = np.sqrt((B(r) ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()).reshape(r.shape); return np.clip(r / v, -6, 6), v


def off(nome, w):
    r = riassunto(nome, G, range(2016, 2021)); cs = {c: r[c].fillna(0).cumsum().to_numpy() for c in ("n", "fl", "sud", "sqn", "qan", "qvn", "dmn")}; a = np.maximum(K - 12 * w, 0); d = {c: np.where(OK, v[K] - v[a], np.nan) for c, v in cs.items()}; n = np.maximum(d["n"], 1)
    f = lambda x: ((B(x) - B(x).shift(1).rolling(60, min_periods=20).mean()) / B(x).shift(1).rolling(60, min_periods=20).std()).clip(-5, 5).to_numpy(); u = lambda x: (B(x) / np.sqrt((B(x).shift(1) ** 2).rolling(60, min_periods=20).mean())).clip(-5, 5).to_numpy()
    return {"att": f(np.log(n)), "dif": f(np.log(np.maximum(d["dmn"], 1e-12) / n)), "prof": f(np.log(np.maximum(d["qan"] + d["qvn"], 1e-9) / n)), "sq": f(d["sqn"] / n), "fl": u(d["fl"]), "sud": u(d["sud"])}


def tavola(nomi, h):
    z = {w: z_prezzo(w)[0] for w in (1, 2, 4, 8, 24, 72, 240)}; s = np.sign(z[4]); s[s == 0] = 1; X = {f"z{w}": v * s for w, v in z.items()}; X["ora"] = np.broadcast_to(np.arange(24)[None, :, None], s.shape).astype(float); X["gs"] = np.broadcast_to(GG.dayofweek.to_numpy()[:, None, None], s.shape).astype(float)
    v1, v60 = z_prezzo(24)[1], z_prezzo(4)[1]; X["vol"] = v60 / np.nanmedian(v60, (0, 1))[None, None]
    for nome in nomi:
        for w in (1, 4):
            for k, v in off(nome, w).items():
                if k in ("att", "dif", "prof"): X[f"{nome[:3]}{k}{w}"] = np.broadcast_to(v[:, :, None], s.shape)
                else:
                    q = np.array([1 if c.startswith(nome[:3]) else -1 if c.endswith(nome[:3]) else 0 for c in H8], float); X[f"{nome[:3]}{k}{w}"] = v[:, :, None] * q[None, None] * s
    f = np.minimum(K + 12 * h, N - 1); y = np.clip(E[f][..., J] - E[K][..., J], -.04, .04).astype(float); y[~OK | (K + 12 * h >= N)] = np.nan; vv = z_prezzo(24)[1]
    lato = -s; cst = np.where(lato > 0, D[K][..., J], D[f][..., J]) + S[K][..., J] + S[f][..., J]; return X, -s * y, cst, vv


if __name__ == "__main__":
    nomi = [x for x in sys.argv[1].split(",") if x]; h = int(sys.argv[2]); X, y, cst, vv = tavola(nomi, h); nomi_x = list(X); M = np.stack([X[k].ravel() for k in nomi_x], 1).astype(np.float32); yv = (y / vv).ravel(); va = np.isfinite(yv) & np.isfinite(M[:, 2])
    an = np.broadcast_to(GG.year.to_numpy()[:, None, None], y.shape).ravel(); pr = np.full(len(yv), np.nan)
    for a in range(2016, 2021):
        tr = va & (an != a); m = HistGradientBoostingRegressor(max_iter=150, learning_rate=.04, max_leaf_nodes=15, min_samples_leaf=3000, l2_regularization=50, random_state=84, max_features=.5, early_stopping=False).fit(M[tr], yv[tr]); q = va & (an == a); pr[q] = m.predict(M[q])
    pu = pr * vv.ravel(); net = pu - cst.ravel(); yy, cc = y.ravel(), cst.ravel(); gi = np.broadcast_to(np.arange(len(GG))[:, None, None], y.shape).ravel(); o = np.broadcast_to(np.arange(24)[None, :, None], y.shape).ravel()
    print("legame previsto-vero", round(float(np.corrcoef(pr[va], yv[va])[0, 1]), 4), {a: round(float(np.corrcoef(pr[va & (an == a)], yv[va & (an == a)])[0, 1]), 3) for a in range(2016, 2021)})
    for so in (0, 2e-4, 4e-4, 8e-4):
        q = va & (net > so); qc = va & (-pu - cc > so); x = np.bincount(gi[q], (yy - cc)[q], len(GG)) + np.bincount(gi[qc], (-yy - cc)[qc], len(GG)); ga = GG.year.to_numpy(); print("soglia", so * 1e4, "n", int(q.sum()), int(qc.sum()), "netto pb", round(1e4 * float((yy - cc)[q].mean()), 2), round(1e4 * float((-yy - cc)[qc].mean()), 2) if qc.any() else None, "t", round(x.mean() / x.std() * np.sqrt(len(x) / max(1, h / 24)), 2), [round(float(x[ga == a].sum()), 2) for a in range(2016, 2021)], "ore", np.bincount(o[q], minlength=24).tolist())
    np.save(TMP / f"pr_{'_'.join(nomi)}_{h}.npy", pr)
