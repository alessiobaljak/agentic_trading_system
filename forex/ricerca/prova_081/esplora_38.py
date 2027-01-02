"""Prova 081, trentottesimo giro: la scelta delle coppie (attesa), il misto acceso solo nei giorni liberi, pesi del misto e del mese, nel conto vero."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import conto, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli
p = rc.prezzi(); A = rc.quote(1.0, 0.0); B = rc.blocco_famiglie(p, .10); att = (A != 0).any(axis=1).to_numpy(); R = []
def una(nome, w, attesa=5.0, tetto=4.7):
    s, d, G = conto(scegli(w, attesa=attesa, tetto=tetto, minima=.03), rc.ORA, dettagli=True, tetto=tetto, minimo=1000); r = riassunto(s); R.append({"nome": nome, **{x: r[x] * 100 if x not in ("sharpe", "t", "mesi") else r[x] for x in r}, "vol": s.std() * 260 ** .5 * 100, "leva": d.leva.mean(), "spese": (d.differenza + d.scarto + d.notte_pagata + d.notte_incassata).sum() * 20}); return s
for a in (2, 5, 15, 40): una(f"ricetta 1 attesa {a}", A * 4 + B * .8, a)
for f, l in ((1.0, 1.0), (.5, 1.0), (0.0, 1.0), (.5, 1.5), (0.0, 1.5), (.3, 2.0)): una(f"misto {f} a fine mese, {l} negli altri", A * 4 + B.mul(np.where(att, f, l), axis=0))
for a, b in ((4.7, .5), (4.7, .8), (4.7, 1.2), (3, .8), (3, 1.2), (2, 1.0), (4, .4)): una(f"mese {a} misto {b}", A * a + B * b)
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
