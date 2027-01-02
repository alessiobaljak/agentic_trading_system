"""Pesi che si imparano camminando: ogni mese una retta con freno su tutto il passato, con pezzi del giorno divisi per liquidità; solo passato, niente scelta a mano dei segni."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.rischio1 import tre_voti


def pezzi(b, pesi, giorni=3):
    out = []
    for w in pesi:
        cs = np.cumsum(b.DR * w[:, None], 0)
        for o in range(giorni): k1, k0 = np.maximum(b.k - 288 * o, 0), np.maximum(b.k - 288 * (o + 1), 0); m = cs[k1] - cs[k0]; m = m - m.sum(1, keepdims=True) / 8; out.append(np.clip(np.nan_to_num(m / b.vol), -1.5, 1.5))
    return np.stack(out, 2)


def cammina(X, Y, lam=.02, primo=80, ogni=21, gruppi=None, mezza=None):
    """p[t] usa solo giorni con rendimento già finito (fino a t-2). gruppi = valute che imparano insieme."""
    p = np.zeros_like(Y); gruppi = gruppi or [list(range(Y.shape[1]))]
    for g in gruppi:
        be = None
        for t in range(primo, len(Y)):
            if be is None or (t - primo) % ogni == 0:
                A = X[20:t - 1][:, g].reshape(-1, X.shape[2]); y = Y[20:t - 1][:, g].ravel(); pe = np.repeat(.5 ** ((t - 2 - np.arange(20, t - 1)) / mezza), len(g)) if mezza else np.ones(len(y)); s = np.sqrt((A ** 2).mean(0)) + 1e-9; B = A / s; be = np.linalg.solve((B * pe[:, None]).T @ B + lam * pe.sum() * np.eye(B.shape[1]), (B * pe[:, None]).T @ y) / s
            p[t, g] = X[t, g] @ be
    return p


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour); po = ((h >= 15) & (h < 17)) * (1 - w); re = (1 - w) * ~((h >= 15) & (h < 17)); Y = np.nan_to_num(np.clip(b7.R / b7.vol, -4, 4)); Y = Y - Y.sum(1, keepdims=True) / 8; G2 = [[0, 1, 4, 5, 6], [2, 3]]
    def punti_(p): q = np.sqrt(pd.Series((p ** 2).mean(1)).rolling(120, min_periods=5).mean().shift(1).to_numpy()); return np.nan_to_num(p / np.where(q > 1e-9, q, np.nan)[:, None]).clip(-3, 3)
    for nome, pe in (("voto", [w]), ("voto e pomeriggio", [w, po]), ("voto, pomeriggio, resto", [w, po, re])):
        X = pezzi(b7, pe)
        for lam in (.01, .1, .5):
            for gn, gr in (("insieme", None), ("due gruppi", G2)): p = punti_(cammina(X, Y, lam, gruppi=gr)); scrivi(f"{nome}, freno {lam}, {gn}, 7", b7.conto(p, 1)); 
            p = punti_(cammina(X[:, COL], Y[:, COL], lam)); scrivi(f"{nome}, freno {lam}, 5", b5.conto(p, 1))
    X = pezzi(b7, [w, po]); [scrivi(f"due gruppi, mezza vita {m}", b7.conto(punti_(cammina(X, Y, .1, gruppi=G2, mezza=m)), 1)) for m in (125, 250, 500)]
