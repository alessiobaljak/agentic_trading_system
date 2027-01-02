"""Famiglia 21: minuto d'entrata attorno al cambio di Londra (segnale fino al minuto prima), entrate divise su piu minuti, avversione e uscita."""
from forex.ricerca.prova_080.f19_stadi import *
if __name__ == "__main__":
    st = lambda nome, *a, **k: print(f"{nome:36s}", giudica(*corsa(*a, **k)), flush=True)
    for J, nn in ((G10P, "v28+s"), (TUTTE_BU, "tutte")):
        for e in (955, 957, 958, 959, 960, 961, 962, 963): st(f"{nn} entrata {e}", [-.25 * (lg(e - 1) - lg(930))], [e], 540, J, av=25)
        for e in (960, 961, 962): st(f"{nn} entrata {e}, segnale 2 minuti prima", [-.25 * (lg(e - 2) - lg(930))], [e], 540, J, av=25)
        for E in ((958, 960, 962), (960, 961, 962), (960, 962), (961, 962)): st(f"{nn} a passi {E}", [-.25 * (lg(e - 1) - lg(930)) for e in E], list(E), 540, J, av=25)
        for u in (420, 480, 510, 570, 600, 660, 720, 900): st(f"{nn} uscita {u}", [-.25 * (lg(961) - lg(930))], [962], u, J, av=25)
    for n in (60, 250): st("covarianza " + str(n), [-.25 * (lg(961) - lg(930))], [962], 540, G10P, n=n, av=25)
    for s in (.03, .3, .6): st("stringi " + str(s), [-.25 * (lg(961) - lg(930))], [962], 540, G10P, stringi=s, av=25)
    st("spese doppie", [-.25 * (lg(961) - lg(930))], [962], 540, G10P, mult=2.0, av=25)
    for a in (900, 915, 945, 950): st("segnale da " + str(a), [-.25 * (lg(961) - lg(a))], [962], 540, G10P, av=25)
    for c in (2., 3.): st("tetto " + str(c), [-.25 * (lg(961) - lg(930))], [962], 540, G10P, tetto=c, av=25)
