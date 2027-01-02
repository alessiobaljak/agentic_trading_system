"""Ricerca 25: come unire sorprese, ciclo della Fed, conferma del prezzo; conto lungo 2008-2020."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083.ricerca_22_sovrapposti import *
def cic(finestre):                                   # finestre = [(da, a, peso)]: rendimenti dei giorni da..a dopo la riunione
    s = pd.Series(0.0, g); i = g.searchsorted(fed)
    for a, b, w in finestre[::-1]:
        for k in i:
            for j in range(a - 1, b):
                if 0 <= k + j < len(g): s.iloc[k + j] = w
    return s
F40, F60, F90 = (norm(I(est & cr, h)) for h in (40, 60, 90)); f = F60.shift(1).fillna(0); l = mo.cambi(Q.G).reindex(g)
pan = (-Q.R[SEI] / Q.v[SEI]).mean(axis=1); pan = pan / pan.rolling(250, min_periods=60).std(); tr = {k: (pan.rolling(k).sum() / np.sqrt(k)).shift(1).fillna(0) for k in (5, 10, 20, 40, 60, 120)}
if __name__ == "__main__":
    q = {}; C = cic([(2, 8, -1)]); q["F60"] = P(f); q["C"] = P(C, SEI, .15); q["F+1.5C"] = P(f + 1.5 * C); q["F+2C"] = P(f + 2 * C)
    for w in (.5, 1): q[f"C +{w} 9-18"] = P(cic([(2, 8, -1), (9, 18, w)]), SEI, .15); q[f"F+1.5(C +{w} 9-18)"] = P(f + 1.5 * cic([(2, 8, -1), (9, 18, w)])); q[f"F+1.5(C +{w} 14-18)"] = P(f + 1.5 * cic([(2, 8, -1), (14, 18, w)]))
    for k in (10, 20, 40, 60, 120):
        for b in (.5, 1.0): h = f * (1 + b * np.sign(f) * np.sign(tr[k])).clip(0, 2); q[f"F conferma{k} {b}"] = P(h); q[f"F conferma{k} {b}+1.5C"] = P(h + 1.5 * C)
    for k in (20, 60): q[f"F+.3tr{k}+1.5C"] = P(f + .3 * tr[k] + 1.5 * C)
    for t in (1.0, 1.5, 2.0): q[f"F taglio {t}+1.5C"] = P(f.clip(-t, t) + 1.5 * C)
    q["segno F+1.5C"] = P(np.sign(f) * (f.abs() > .3) + 1.5 * C); q["tanh"] = P(1.5 * np.tanh(f) + 1.5 * C)
    for b in (["USDSEK", "USDNOK", "USDZAR"], ["USDSEK", "USDNOK", "USDPLN", "USDZAR"], ["USDSEK", "USDNOK", "USDZAR", "USDMXN", "USDSGD"], SEI + ["EURUSD", "AUDUSD"], ["USDSEK", "USDNOK", "USDSGD"], ["EURUSD", "AUDUSD"], ["USDSEK"], ["USDZAR"], ["USDSGD"], ["USDMXN"], ["USDNOK"], ["USDPLN"]): q["F+1.5C " + " ".join(x.replace("USD", "") for x in b)] = P(f + 1.5 * C, b)
    print(righe(Q, q))
