"""Prova 009: controlli prima di ogni rendimento (dati, tabella delle differenze, conteggio dei casi con la regola in pip)."""
import pandas as pd
from multiprocessing import Pool
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_009.motore import Coppia


def uno(c):
    x = Coppia(c)
    anni = pd.Series(x.t.year).value_counts()
    male = int(((x.o <= 0) | (x.h < x.l) | (x.o > x.h) | (x.o < x.l)).sum())
    validi = sum(1 for _ in x.segnali(False))
    feriali = len(x.giorni)
    return dict(coppia=c, anni=len(anni), fine=str(x.t[-1]), minuti_min=int(anni.min()), candele_rotte=male, giorni_feriali=feriali,
                giorni_validi=validi, giorni_saltati=len(dati.calendario()) - validi, in_tabella=c in spese._tabella())


if __name__ == "__main__":
    with Pool(2) as p: d = pd.DataFrame(p.map(uno, TUTTE))
    d.to_csv("forex/ricerca/prova_009/controllo_dati.csv", index=False)
    print("coppie", len(d), "anni", d.anni.min(), "fine max", d.fine.max(), "candele rotte", d.candele_rotte.sum(), "in tabella", d.in_tabella.sum())
    print("minuti minimi in un anno", d.minuti_min.min(), "giorni saltati min/mediana/max", d.giorni_saltati.min(), d.giorni_saltati.median(), d.giorni_saltati.max())
    print(d.nlargest(5, "giorni_saltati")[["coppia", "giorni_saltati"]].to_string(index=False))
    x = Coppia("GBPUSD"); casi = {}
    for r, finta, dist, prot, ob in x.segnali(True):
        if x.entrata(r, finta, dist) is not None: casi[r.g.year] = casi.get(r.g.year, 0) + 1
    print("casi in pip su GBPUSD:", casi, sum(casi.values()))
