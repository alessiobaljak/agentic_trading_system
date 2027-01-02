"""Seconda serie di candidate sul motore intero: l'orologio al posto del voto, l'ora del ribilanciamento, il peso del pomeriggio."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.motore84 import conto, tempo
from forex.ricerca.prova_084.segnale84 import *
from forex.ricerca.prova_084.prova_motore import scheda

V5 = ["EUR", "GBP", "JPY", "CHF", "CAD"]


def fascia(a, c): ny = tempo()[0].tz_localize("UTC").tz_convert("America/New_York"); h = np.asarray(ny.hour + ny.minute / 60); return ((h >= a) & (h < c)).astype(float)


def sette(z, ora=19, k=.5, a=15, c=17): p = -scala(mossa(fascia(a, c), ora, 48)); u = z + k * p; u[:, [2, 3]] = p[:, [2, 3]]; return u


if __name__ == "__main__":
    w3 = tre_voti(); z3 = punti(w3); S = {}; f = lambda n, u, V, r=.0125, ora=19, s=("EURUSD", "GBPUSD"), **k: S.update({n: scheda(n, conto(in_quote(u, V, r, ora, s), V, ora, **k))})
    for a, c in ((16.5, 20), (17, 20), (16, 20)): z = punti(fascia(a, c)); f(f"orologio {a}-{c}, 5", z, V5); f(f"orologio {a}-{c} + pomeriggio, 7", sette(z), SETTE)
    for ora in (20, 21, 3): z = punti(w3, ora); f(f"tre voti, 5, alle {ora}", z, V5, ora=ora); f(f"tre voti + pomeriggio, 7, alle {ora}", sette(z, ora), SETTE, ora=ora)
    f("7 con peso .25", sette(z3, k=.25), SETTE); f("7 con spese doppie", sette(z3), SETTE, mult=2); f("7 rischio .01", sette(z3), SETTE, .01); f("7 rischio .015", sette(z3), SETTE, .015)
