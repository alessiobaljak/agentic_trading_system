"""Prova 081, ventesimo giro: i blocchi nel conto vero (coppie, spese per ordine, notti, taglia minima)."""
import time
import numpy as np, pandas as pd, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from forex.ricerca.prova_081.esplora_19 import bloccoA, bloccoB, bloccoC
from forex.ricerca.prova_081.conto import conto, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli
from forex.ricerca.prova_081.lab import CAL, prova
A, B = bloccoA(), bloccoB(); a, b, g = bloccoC(); C = (a + b + g) / 3; R = {}
for n, w in (("A 4", A * 4), ("B 6%", B * .6), ("A4+B6", A * 4 + B * .6), ("A4+B6+C", A * 4 + B * .6 + C * 1.2), ("A4+B3+C", A * 4 + B * .3 + C * 1.2)):
    w = w.reindex(CAL).fillna(0.0); t = time.time(); q = scegli(w, minima=.03); dt = time.time() - t
    for mi in (0, 1000): s, d, pc = conto(q, 11, dettagli=True, minimo=mi); r = riassunto(s); r.update({"leva": d.leva.mean(), "levamax": d.leva_apertura.max(), "spread": d.differenza.sum() / 5 + d.scarto.sum() / 5, "notti": d.notte_pagata.sum() / 5 + d.notte_incassata.sum() / 5, "prezzo": d.prezzo.sum() / 5, "lab": prova(w).mean() * 260}); R[f"{n} min{mi}"] = r
    print(n, "secondi", round(dt, 1))
print((pd.DataFrame(R).T * 100).round(1).to_string())
