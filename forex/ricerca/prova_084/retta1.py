"""Una retta con freno (ridge) su tutti i movimenti orari degli ultimi tre giorni, da soli e pesati col voto: impara su quattro anni, si guarda sul quinto. Trova qualcosa oltre al segnale principale?"""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.rischio1 import tre_voti


def blocchi(b, w, ore=72, passo=2):
    cs = np.cumsum(b.DR * w[:, None], 0); out = []
    for o in range(0, ore, passo): k1, k0 = np.maximum(b.k - 12 * o, 0), np.maximum(b.k - 12 * (o + passo), 0); m = cs[k1] - cs[k0]; m = m - m.sum(1, keepdims=True) / 8; out.append(np.nan_to_num(m / b.vol))
    return np.clip(np.stack(out, 2), -1.5, 1.5)                                        # giorno, valuta, blocco


def fuori_anno(X, Y, lam):
    p = np.zeros_like(Y)
    for a in range(2016, 2021):
        tr = ANNI != a; A = X[tr].reshape(-1, X.shape[2]); y = Y[tr].ravel(); s = A.std(0) + 1e-9; A = A / s; be = np.linalg.solve(A.T @ A + lam * len(A) * np.eye(A.shape[1]), A.T @ y); p[~tr] = (X[~tr] / s) @ be
    return p


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); uno = np.ones(len(G)); Y = np.nan_to_num(np.clip(b7.R / b7.vol, -4, 4)); Y = Y - Y.sum(1, keepdims=True) / 8; base = ((segnale(b7, w, 48) + segnale(b7, w, 72)) / 2)
    scrivi("principale", b5.conto(base[:, COL], 1)); XA, XB = blocchi(b7, uno), blocchi(b7, w, 72, 24); sc = lambda p: p / (np.sqrt(np.mean(p ** 2)) + 1e-12)
    for nome, X in (("tutte le ore, 3 giorni", XA), ("pesate col voto, 3 giorni", XB), ("insieme", np.concatenate([XA, XB], 2)), ("tutte le ore, 1 giorno", XA[:, :, :12])):
        for lam in (.01, .1, 1, 10):
            p = fuori_anno(X[:, COL], Y[:, COL], lam); scrivi(f"{nome}, freno {lam}", b5.conto(sc(p), 1))
    p = fuori_anno(XA[:, COL], Y[:, COL], 1); scrivi("principale + retta", b5.conto(sc(p) * .5 + base[:, COL], 1)); A = XA[:, COL].reshape(-1, 36); s = A.std(0); be = np.linalg.solve((A / s).T @ (A / s) + len(A) * np.eye(36), (A / s).T @ Y[:, COL].ravel()); print("pesi per blocco (x1000), dal più recente (17-19):", np.round(1e3 * be, 1).tolist())
