"""Prova 033: due controlli del motore della coppia sola: somma delle operazioni = conto finale, e stesso verso del gruppo sulle coppie col dollaro."""
import numpy as np
from forex.ricerca.prova_033 import motore as m

for c in ("EURUSD", "USDJPY", "EURGBP", "GBPJPY"):
    s, o, _ = m.sola(c)
    fine = m.CONTO * float(np.prod(1 + s.to_numpy()))
    print(c, "conto - 10000 - somma operazioni =", round(fine - m.CONTO - float(o["netto_dollari"].sum()), 6), "ops", len(o))
S, _, _ = m.segnali_gruppo(m.NOVE, 2)
originale = m.punteggi
for c, v, verso in (("EURUSD", "EUR", 1), ("USDJPY", "JPY", -1)):
    visti = []
    def spia(R, Y, n):
        r = originale(R, Y, n); visti.append(float(r[0][0])); return r
    m.punteggi = spia; m.sola(c); m.punteggi = originale
    a = S[:, m.NOVE.index(v)]; a = a[~np.isnan(S).all(axis=1)] * verso
    b = np.array(visti)
    if len(a) == len(b):
        ok = ~np.isnan(a) & ~np.isnan(b)
        print(c, "giorni", len(a), "scarto massimo dal gruppo", float(np.max(np.abs(a[ok] - b[ok]))))
    else:
        print(c, "giorni diversi", len(a), len(b))
