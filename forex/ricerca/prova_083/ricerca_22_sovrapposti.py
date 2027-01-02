"""Ricerca 22: sorprese piu' ciclo della Federal Reserve, da soli e insieme, sul conto lungo; finestre vicine per vedere se il risultato e' fragile."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca.prova_083.lungo import *
from forex.ricerca.prova_083.ricerca_20_composto import Q, g, c, SEI, COP, I, norm, paniere, est, cr
fed = pd.DatetimeIndex(sorted(set(c0 for c0 in ar.calendario_economico().query("Currency=='USD'").pipe(lambda x: x[x.Event.str.contains("^Federal Funds Rate", regex=True)]).giorno)))
def ciclo(dopo=(1, 8), prima=None, peso_prima=.5):
    """+1 = tenere la valuta estera. Nel giorno d si decide per il rendimento dal cambio di d a quello di d+1 (giorno k+1 dalla riunione)."""
    s = pd.Series(0.0, g); i = g.searchsorted(fed)
    for k in i:
        for j in range(dopo[0], dopo[1]): 
            if k + j < len(g): s.iloc[k + j] = -1
        if prima:
            for j in range(prima[0], prima[1]):
                if 0 <= k + j < len(g) and s.iloc[k + j] == 0: s.iloc[k + j] = peso_prima
    return s
def P(s, cop=SEI, meta=.10, fascia=.25): return paniere(s.shift(-1).ffill(), cop, meta, fascia)        # il calendario della Fed si conosce prima: paniere() sposta di un giorno, qui si compensa
if __name__ == "__main__":
    q = {}; F = norm(I(est & cr, 40)); F60 = norm(I(est & cr, 60))
    for a in ((1, 6), (1, 7), (1, 8), (1, 9), (1, 10), (2, 8), (0, 8), (3, 8), (1, 4), (4, 8)): q[f"fed {a}"] = P(ciclo(a), SEI, .15)
    q["fed (1,8) prima -6,0"] = P(ciclo((1, 8), (-6, 0), 1.0), SEI, .15); q["fed (1,8) prima -5,1"] = P(ciclo((1, 8), (-5, 1), 1.0), SEI, .15)
    for b in (SEI + ["EURUSD", "AUDUSD"], ["USDSEK", "USDNOK", "USDZAR"], ["USDPLN", "USDHUF", "USDCZK"], ["EURUSD", "AUDUSD"]): q["fed (1,8) " + " ".join(x.replace("USD", "") for x in b)] = P(ciclo(), b, .15)
    for l in (.5, 1, 1.5, 2): q[f"F40+{l}fed"] = P(F.shift(1).fillna(0) * 1.0 + l * ciclo())
    for l in (1, 1.5): q[f"F60+{l}fed"] = P(F60.shift(1).fillna(0) + l * ciclo()); q[f"F60+{l}fed+.5prima"] = P(F60.shift(1).fillna(0) + l * ciclo((1, 8), (-6, 0)))
    q["F60+1.5fed SEK NOK ZAR PLN"] = P(F60.shift(1).fillna(0) + 1.5 * ciclo(), ["USDSEK", "USDNOK", "USDPLN", "USDZAR"])
    print(righe(Q, q))
