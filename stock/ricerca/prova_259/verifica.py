"""Prova 259: controllo del motore. Con spese, prestito e debito a zero la V1 del motore deve coincidere con un conto rifatto a parte
(solo prodotti di prezzi). Non è una versione nuova. Uso: python3 -m stock.ricerca.prova_259.verifica"""
import numpy as np, pandas as pd

from stock.ricerca.prova_259 import motore
from stock.ricerca.prova_259.prepara import INIZIO, QUI
from stock.ricerca.prova_259.prova import prepara_mercato

s, cal, m, U, G, nomi = prepara_mercato()
C = pd.read_csv(QUI / "calendario.csv", parse_dates=["entrata", "uscita"])
i0, iN = cal.get_loc(INIZIO), len(cal) - 1
gr = {k: x.k.to_numpy() for k, x in G.groupby(["mese", "gruppo"])}
F = [(r.i_entrata, r.i_uscita, gr[(r.mese, "vicini")], gr[(r.mese, "lontani")]) for r in C.itertuples()]
motore.SEC = motore.FINRA = motore.ASTA = motore.SCARTO = motore.PRESTITO = motore.DEBITO = 0.0
eq, _ = motore.simula(m, F, i0, iN, "V1", prestito=0.0)

E, prima, spy = 10000.0, i0, m.spy_a
for a, b, vic, lon in F:
    E *= spy[a] / spy[prima]
    f = m.ca / m.cr

    def pezzo(j, i):
        x = m.asta[i, j]
        x = np.where(m.presente[i, j] & (np.abs(x / m.cr[i, j] - 1) <= 0.05), x, m.cr[i, j])
        return x * f[i, j]

    v = vic[m.presente[a, vic] & m.presente[a - 1, vic]]
    l = lon[m.presente[a, lon] & m.presente[a - 1, lon]]
    rif = m.cr[a - 1, l]
    rif = np.where(np.abs(f[a, l] / f[a - 1, l] - 1) > 0.2, rif * f[a - 1, l] / f[a, l], rif)
    si = np.ones(len(l), bool)
    while (via := si & (rif > E / si.sum())).any():
        si &= ~via
    l, rif = l[si], rif[si]
    valore = np.floor(E / len(l) / rif) * (pezzo(l, a) / f[a, l])
    E += E * np.mean(pezzo(v, b) / pezzo(v, a) - 1) - np.sum(valore * (pezzo(l, b) / pezzo(l, a) - 1))
    prima = b
E *= spy[iN] / spy[prima]
print("motore", round(float(eq[-1]), 2), "rifatto", round(float(E), 2), "differenza relativa", float(eq[-1] / E - 1))
