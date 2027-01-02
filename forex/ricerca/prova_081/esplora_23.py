"""Prova 081, ventitreesimo giro: quanto di ogni blocco, nel conto vero; leva del ciclo del mese ferma o secondo la volatilità; misto ridotto nei giorni di fine mese."""
import sys
import numpy as np, pandas as pd, contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from forex.ricerca.prova_081.esplora_19 import bloccoA, bloccoC
from forex.ricerca.prova_081.esplora_22 import fam, Z
from forex.ricerca.prova_081.conto import conto, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli
from forex.ricerca.prova_081 import lab
from forex.ricerca.prova_081.lab import G10, CAL, quote, prezzi
A = bloccoA(); Bs = fam("fondi") + fam("ritorno") + fam("fiducia"); a, b, g = bloccoC(); C = (a + b + g) / 3; B1 = quote(Bs, lisciato=8, rischio=.10)
v3 = prezzi(11)[["EUR", "GBP", "CHF"]].mean(axis=1).diff().ewm(halflife=20, min_periods=40).std() * 260 ** .5; ve = (v3.expanding(250).median() / v3).clip(.4, 1.5)
def vero(w, minimo=1000, **k): q = scegli(w.reindex(CAL).fillna(0.0), minima=.03); s, d, pc = conto(q, 11, dettagli=True, minimo=minimo, **k); r = riassunto(s); r.update(leva=d.leva.mean(), levamax=d.leva_apertura.max(), vol=s.std() * 260 ** .5, spese=(d.differenza + d.scarto + d.notte_pagata).sum() / 5); return r, s, d, q
if __name__ == "__main__":
    R = {}; att = (A != 0).any(axis=1).reindex(B1.index).fillna(False).to_numpy()
    for n, w in {"A4": A * 4, "A4 secondo vol": A.mul(ve, axis=0) * 4, "A5": A * 5, "B10": B1, "B15": B1 * 1.5, "B20": B1 * 2, "A3+B10": A * 3 + B1, "A4+B10": A * 4 + B1, "A4+B10 ridotto": A * 4 + B1.mul(np.where(att, .4, 1.0), axis=0), "A4+B15 ridotto": A * 4 + B1.mul(np.where(att, .6, 1.5), axis=0), "A4+B15": A * 4 + B1 * 1.5, "A4+B10+C": A * 4 + B1 + C * 1.5, "A3+B15+C": A * 3 + B1 * 1.5 + C * 1.5}.items(): R[n] = vero(w)[0]
    d = pd.DataFrame(R).T; d[["sharpe", "t", "leva", "levamax"]] /= 100; d["mesi"] /= 100; print((d * 100).round(1).to_string())
