"""Quando torna indietro il movimento poco liquido: rendimento lordo giorno per giorno dopo (19-19 di New York) e dentro il giorno; per anno, per valuta, per giorno della settimana."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); v = comp("EURUSD"); w = morb(v); z = segnale(b7, w, 24)[:, COL]; R = np.clip(b5.R / b5.vol, -5, 5); R = np.nan_to_num(R)
    def tt(x): return f"{x.mean():.3f}/{x.mean() / x.std() * np.sqrt(len(x)):.1f}"
    print("ritardo in giorni: unità di rischio per z / t"); print({k: tt((np.roll(z, k, 0) * R).sum(1)[60:]) for k in range(0, 10)})
    for nome, pe in {"solo illiquido": w, "sera liquida": ((loc.hour >= 15) & (loc.hour < 19)) * (1 - w), "resto": (1 - w) * ~((loc.hour >= 15) & (loc.hour < 19))}.items(): zz = segnale(b7, pe, 24)[:, COL]; print(nome, {k: tt((np.roll(zz, k, 0) * R).sum(1)[60:]) for k in range(0, 8)})
    z3 = segnale(b7, w, 72)[:, COL]; print("dentro il giorno, segnale 72 ore, pezzi da 19 a:"); pr = None; J = b5.J; e0 = prendi(E, idx(19), J); ris = {}
    ore = [19, 21, 23, 1, 3, 5, 7, 9, 11, 13, 15, 16.5]
    for a, c in zip(ore[:-1], ore[1:]): y = (prendi(E, idx(c), J) - prendi(E, idx(a), J)) * b5.seg / b5.vol; ris[f"{a}-{c}"] = tt(np.nan_to_num(z3 * np.clip(y, -5, 5)).sum(1)[60:])
    y = b5.R - np.nan_to_num((prendi(E, idx(16.5), J) - e0) * b5.seg); ris["16.5-19"] = tt(np.nan_to_num(z3 * np.clip(y / b5.vol, -5, 5)).sum(1)[60:]); print(ris)
    print("per valuta", {x: [tt((z3 * R)[ANNI == a][:, i]) for a in range(2016, 2021)] + [tt((z3 * R)[60:, i])] for i, x in enumerate(P5)}); print("per giorno", {g: tt((z3 * R).sum(1)[GG.dayofweek == g]) for g in range(5)})
