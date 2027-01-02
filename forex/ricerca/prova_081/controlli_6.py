"""Prova 081: il blocco mese con i prezzi di un'altra fonte (cambi ufficiali della Banca centrale europea, 14:15 di Francoforte, solo 2016-2020), senza spese, accanto agli stessi giorni con
i prezzi a un minuto alle 8:10-9:10 di New York."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc, lab
b = ar.cambi_bce(); X = pd.DataFrame({v: np.log(b["USD"]) - (np.log(b[v]) if v != "EUR" else 0) for v in rc.EUROPA}).reindex(rc.CAL).ffill(); w = rc.blocco_mese(None)[rc.EUROPA]
uno = (w * (X.shift(-1) - X).fillna(0.0)).sum(axis=1); due = (w * lab.mercato(9)["avanti"][rc.EUROPA]).sum(axis=1)
for n, x in (("Banca centrale europea", uno), ("minuti, 9:10 di New York", due)): print(f"{n:28s} Sharpe {lab.sh(x):.2f}", {int(a): round(float(v) * 100, 1) for a, v in x.groupby(x.index.year).sum().items()})
print("legame fra le due serie", round(float(np.corrcoef(uno, due)[0, 1]), 2))
