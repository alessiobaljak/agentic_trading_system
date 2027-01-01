"""Riprova del conto: somma delle operazioni contro il conto finale; lordo settimanale contro un calcolo semplice apertura su apertura."""
import numpy as np
import pandas as pd
from research.programma7 import trecentosessantacinquesima_calcolo as c

D = "research/programma7/risultati_trecentosessantacinquesima/"
d = c.Dati()
for v in "ABC":
    ops = pd.read_csv(D + f"operazioni_{v}.csv")
    g = pd.read_csv(D + f"giorni_dettaglio_{v}.csv").set_index("giorno")
    lordo = g.netto + g.spese + g.funding
    sc = c.scelte(d, v)
    diff = []
    for m in c.LUNEDI[:-1]:
        _, su, giu = sc[m]
        a, b = m - d.t0, m - d.t0 + 7
        def resa(j):
            fine = d.O[b, j] if d.vivo[b, j] else d.lc[b - 1, j]
            return fine / d.O[a, j] - 1 if d.vivo[a, j] else 0.0
        semplice = 0.5 * np.mean([resa(j) for j in su]) if su else 0.0
        if giu:
            semplice -= 0.5 * np.mean([resa(j) for j in giu])
        if v == "B" and su:
            semplice -= 0.5 * resa(d.btc)
        # il lordo del conto va da mezzanotte a mezzanotte, che e' l'apertura del lunedi dopo
        conto = g.conto.loc[m + 6] / (g.conto.loc[m - 1] if m - 1 in g.index else 1000.0) - 1
        conto += (g.spese.loc[m:m + 6] + g.funding.loc[m:m + 6]).sum()
        diff.append(conto - semplice)
    x = np.abs(diff)
    k = int(x.argmax()); print("settimana dello scarto massimo", pd.Timestamp(c.LUNEDI[k], unit="D").date(), round(float(diff[k]), 4))
    print(v, "somma operazioni %.2f, conto finale - 1000 %.2f; scarto settimanale mediano %.4f, 95o %.4f, massimo %.3f"
          % (ops.pnl.sum(), g.conto.iloc[-1] - 1000, np.median(x), np.quantile(x, 0.95), x.max()))
