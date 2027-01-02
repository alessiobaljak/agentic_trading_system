"""Aggiunge la sterlina al voto di liquidità; memoria per giorni; peso ai passi; attività in valore assoluto."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); nomi = sys.argv[1].split(","); vv = {n: comp(n) for n in nomi}; e = vv["EURUSD"]; f = lambda n, z, **k: scrivi(n, b5.conto(z[:, COL] if z.shape[1] == 7 else z, 1, **k)); f("euro", segnale(b7, morb(e)))
    for n in nomi[1:]: f("voto da " + n, segnale(b7, morb(vv[n])))
    for c in (.15, .2, .25, .3): f(f"media dei voti, soglia {c}", segnale(b7, morb(np.nanmean(list(vv.values()), 0), c)))
    f("media dei pesi", segnale(b7, np.mean([np.nan_to_num(morb(x)) for x in vv.values()], 0))); f("tutti poco liquidi (prodotto)", segnale(b7, np.prod([np.nan_to_num(morb(x, .25)) for x in vv.values()], 0))); f("almeno uno", segnale(b7, 1 - np.prod([1 - np.nan_to_num(morb(x, .15)) for x in vv.values()], 0)))
    w = morb(e); z = {k: segnale(b7, w, 24) for k in (0,)}[0]; L = lambda k: np.roll(z, k, 0)
    for p in ((1, 1), (1, 2), (1, 1.5, .5), (1, 2, 1), (1, 1, 1), (.5, 1, .5)): f(f"giorni {p}", sum(q * L(i) for i, q in enumerate(p)) / sum(p))
    for o in (36, 48, 54, 60, 66, 72, 84): f(f"ore {o}", segnale(b7, w, o))
