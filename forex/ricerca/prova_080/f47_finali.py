"""Famiglia 47: le tre ricette come sono scritte in ricette.py, e i vicini di ogni scelta."""
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati()
    for N in (1, 2, 3): prova(f"ricetta {N}", RICETTE[N], d)
    for nome, k in (("avversione 7", dict(avversione=7.)), ("avversione 15", dict(avversione=15.)), ("tetto 4", dict(tetto=4.)), ("tetto 3", dict(tetto=3.)), ("valuta 2", dict(per_valuta=2.)), ("senza tetto per valuta", dict(per_valuta=0)), ("prudenza 1", dict(prudenza=1.)), ("prudenza 1,5", dict(prudenza=1.5)), ("60 notti", dict(notti=60)), ("250 notti", dict(notti=250)), ("stringi 0,3", dict(stringi=.3))):
        for N in (1, 2, 3): prova(f"ricetta {N} {nome}", {**RICETTE[N], **k}, d)
