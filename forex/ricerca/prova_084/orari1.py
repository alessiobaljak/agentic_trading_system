"""Ora del ribilanciamento per il segnale dei tre voti, cinque valute; e ribilanciare solo in certi giorni; scala del rischio."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.profilo2 import medio

if __name__ == "__main__":
    nz = np.nan_to_num; e, g = comp("EURUSD"), comp("GBPUSD"); w = (nz(morb(e)) + nz(morb(g, .25)) + nz(morb(medio(e, 20), .25))) / 3; X = {}
    for en in (18.5, 19, 19.5, 20, 20.5, 21, 22, 23, 0, 1, 2, 3, 4, 6, 8, 11, 13, 15):
        b7, b5 = Banco(P7, en=en), Banco(P5, en=en); z = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; r = b5.conto(z[:, COL], 1); scrivi(f"ribilancia alle {en}", r); X[en] = r[0]
    b7, b5 = Banco(P7), Banco(P5); z = (segnale(b7, w, 48) + segnale(b7, w, 72))[:, COL] / 2; f = lambda n, z, **k: scrivi(n, b5.conto(z, 1, **k)); s = np.sign(z); a = np.abs(z)
    f("solo segno", s * .8); f("radice", s * np.sqrt(a)); f("quadrato", s * a * a * .7); f("solo |z|>.5", np.where(a > .5, z, 0)); f("solo |z|>1", np.where(a > 1, z, 0) * 1.2); am = np.abs(z).mean(1, keepdims=True); f("normalizzato per la media di |z| (10 giorni)", z / pd.DataFrame(am).rolling(10, min_periods=1).mean().to_numpy() * .8)
    for ba in (.1, .2, .3, .5): f(f"banda {ba}", z, banda=ba)
