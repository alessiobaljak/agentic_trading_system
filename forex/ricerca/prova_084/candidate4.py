"""Quarta serie: le forme messe insieme."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.ricette import *
from forex.ricerca.prova_084.segnale84 import *
from forex.ricerca.prova_084.forme_vecchie import con_pomeriggio
from forex.ricerca.prova_084.prova_motore import scheda

if __name__ == "__main__":
    w = tre_voti(); z1 = con_pomeriggio(punti(w)); z2 = punti(w) * np.isin(range(7), OCEANICHE, invert=True); z3 = punti_per_valuta(fuori_casa() * fascia(15, 20)[:, None]); S = {}; f = lambda n, u, **k: S.update({n: scheda(n, conto(in_quote(u, SETTE, RISCHIO, ORA), SETTE, ORA, dentro=True, **k))})
    f("1 e casa orologio", (z1 + z3) / 2); f("1, 2 e casa", (z1 + z2 + z3) / 3); f("2 e casa", (z2 + z3) / 2); f("1 e casa, spese doppie", (z1 + z3) / 2, mult=2); f("casa orologio", z3)
