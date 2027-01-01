"""Prova 009: da dove viene lo scarto fra il conteggio dei casi delle regole e il nostro (solo conteggi)."""
from forex.ricerca.prova_009.motore import Coppia

x = Coppia("GBPUSD")
for nome, mult in (("con differenza", 1.0), ("senza differenza sull'acquisto", 0.0)):
    casi = {}
    for r, finta, dist, prot, ob in x.segnali(True):
        if x.entrata(r, finta, dist, mult) is not None: casi[r.g.year] = casi.get(r.g.year, 0) + 1
    print(nome, casi, sum(casi.values()))
