"""Terza serie sul motore intero: la regola «fuori casa», con e senza offerte."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.ricette import *
from forex.ricerca.prova_084.segnale84 import *
from forex.ricerca.prova_084.forme_vecchie import con_pomeriggio
from forex.ricerca.prova_084.prova_motore import scheda

if __name__ == "__main__":
    F, h, w, e = fuori_casa(), fascia(15, 20), tre_voti(), peso(voto()); S = {}; f = lambda n, u, V=SETTE, r=RISCHIO, ora=19, **k: S.update({n: scheda(n, conto(in_quote(u, V, r, ora), V, ora, **k))})
    forme = {"casa orologio": h, "casa x (.5 + tre voti)": h * (.5 + w), "casa x (.5 + euro)": h * (.5 + e), "casa x (.25 + tre voti)": h * (.25 + w), "casa: tre voti o 15-17": np.maximum(w, fascia(15, 17)), "casa: (.5+tre) x 15-20, resto tre": np.where(h > 0, .5 + w, w)}
    for n, p in forme.items(): f(n, punti_per_valuta(F * p[:, None]))
    for ora in (20, 3): f(f"casa x (.5 + tre voti) alle {ora}", punti_per_valuta(F * (h * (.5 + w))[:, None], ora), ora=ora)
    f("casa x (.5 + tre voti) spese doppie", punti_per_valuta(F * (h * (.5 + w))[:, None]), mult=2); f("ricetta 1", con_pomeriggio(punti(w))); print(pd.DataFrame(S).corr().round(2).iloc[-1].to_dict())
