"""Famiglia 61: gli ordini arrotondati a mille unita della prima valuta su un conto da 10.000 dollari (il lotto piu piccolo di molti intermediari), e a lotti piu grandi."""
from forex.ricerca.prova_080 import motore_lotti as L
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati()
    for lotto in (0., 1000., 2000., 5000.):
        L.LOTTO = lotto
        for N in (1, 2, 3): s, op, pe, W, pc = L.calcola(L.RICETTE[N], d); print(f"lotto {lotto:.0f} ricetta {N}", voto(s), "ordini", len(op), flush=True)
