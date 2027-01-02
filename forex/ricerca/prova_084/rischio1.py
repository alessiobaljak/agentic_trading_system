"""Pesi con i legami fra le valute (matrice dei movimenti), scala del rischio sul conto intero, e che cosa succede nei giorni estremi."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.profilo2 import medio


def tre_voti(): nz = np.nan_to_num; e, g = comp("EURUSD"), comp("GBPUSD"); return (nz(morb(e)) + nz(morb(g, .25)) + nz(morb(medio(e, 20), .25))) / 3


def conto_pesi(b, x, leva=4.5, mult=1.0):
    w = np.nan_to_num(x); w = w * np.minimum(1, leva / np.maximum(np.abs(w).sum(1), 1e-9))[:, None]; dw = np.diff(w, axis=0, prepend=0); g = (w * b.R).sum(1); c = (np.abs(dw) * b.meta * mult).sum(1) - (np.where(w > 0, b.nc, b.nv) * np.abs(w)).sum(1); return g - c, g, c, np.abs(w).sum(1)


def matrice(b, z, n=60, ritira=.5, bersaglio=.01):
    """x = inversa della matrice dei movimenti (ritirata verso la diagonale) per il rendimento atteso z * vol, scalata a un rischio uguale ogni giorno medio."""
    out = np.zeros_like(z)
    for t in range(25, len(z)):
        R = b.R[max(0, t - 1 - n):t - 1]; S = np.cov(R.T); d = np.sqrt(np.diag(S)); S = (1 - ritira) * S + ritira * np.diag(d ** 2); out[t] = np.linalg.solve(S, z[t] * d) * bersaglio / np.sqrt(len(d)) / 1.0
    return out


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = tre_voti(); z = ((segnale(b7, w, 48) + segnale(b7, w, 72)) / 2)[:, COL]; scrivi("base tre voti", b5.conto(z, 1))
    for n in (60, 120):
        for r in (.3, .5, .7, .9): scrivi(f"matrice {n} giorni, ritiro {r}", conto_pesi(b5, matrice(b5, z, n, r)))
    for r in (.0075, .01, .0125, .015): scrivi(f"matrice 60, .5, rischio {r}", conto_pesi(b5, matrice(b5, z, 60, .5, r)))
    for n in (20, 40, 60, 120): v = np.sqrt(pd.DataFrame(b5.R ** 2).rolling(n, min_periods=15).mean().shift(2).to_numpy()); scrivi(f"volatilità su {n} giorni", conto_pesi(b5, z * .01 / v / np.sqrt(5)))
    x = b5.conto(z, 1)[0]; o = np.argsort(x); print("peggiori", [(str(GG[i].date()), round(100 * x[i], 1)) for i in o[:6]], "migliori", [(str(GG[i].date()), round(100 * x[i], 1)) for i in o[::-1][:6]])
