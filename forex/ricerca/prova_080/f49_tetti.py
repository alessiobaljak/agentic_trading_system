"""Famiglia 49: tetto per singola valuta dentro l'ottimo (il salto di una moneta sola non deve fare troppo male)."""
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati()
    for N in (1, 2, 3):
        for t, av in ((0., 10.), (3., 10.), (2.5, 10.), (2., 10.), (1.5, 10.), (3., 8.), (2.5, 7.), (2., 6.)):
            s, op, pe, W, pc = prova(f"ricetta {N} tetto {t} avv {av}", {**RICETTE[N], "per_valuta": t, "avversione": av}, d); e = np.abs(W @ GAMBE).max(1); print("   esposizione in una valuta: media, 95, massima", np.round([e.mean(), np.quantile(e, .95), e.max()], 2), "24 giugno 2016", round(float(s.netto["2016-06-24"]) * 100, 1))
