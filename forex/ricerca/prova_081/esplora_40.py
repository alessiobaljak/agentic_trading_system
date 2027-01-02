"""Prova 081, quarantesimo giro: il modello di solo prezzo nel programma delle ricette, da solo e accanto alle famiglie, nel conto vero."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import conto, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli
p = rc.prezzi(); A = rc.quote(4.7, 0.0); R = []
def una(nome, w):
    s, d, G = conto(scegli(w, attesa=15, tetto=4.7, minima=.03), rc.ORA, dettagli=True, tetto=4.7, minimo=1000); r = riassunto(s); R.append({"nome": nome, **{x: r[x] * 100 if x not in ("sharpe", "t", "mesi") else r[x] for x in r}, "vol": s.std() * 260 ** .5 * 100, "leva": d.leva.mean(), "sh17-20": s["2017":].mean() / s["2017":].std() * 260 ** .5})
B = {"famiglie": dict(impara=0.0), "modello": dict(pesi=(0, 0, 0)), "famiglie e modello": dict(), "modello e fondi": dict(pesi=(1, 0, 0)), "modello, fondi e fiducia": dict(pesi=(1, 0, 1)), "famiglie e modello mezzo": dict(impara=.5), "famiglie e modello doppio": dict(impara=2.0)}
for n, k in B.items(): una(n, rc.blocco_famiglie(p, .15, **k))
for n in ("famiglie", "modello", "famiglie e modello"): una("mese + " + n, A + rc.blocco_famiglie(p, .08, **B[n]))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
