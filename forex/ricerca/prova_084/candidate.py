"""Le forme candidate sul motore intero."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.motore84 import conto, tempo
from forex.ricerca.prova_084.segnale84 import *
from forex.ricerca.prova_084.prova_motore import scheda

V5 = ["EUR", "GBP", "JPY", "CHF", "CAD"]


def sera() -> np.ndarray: ny = tempo()[0].tz_localize("UTC").tz_convert("America/New_York"); return np.asarray((ny.hour >= 15) & (ny.hour < 17)).astype(float)


if __name__ == "__main__":
    w3, w1 = tre_voti(), peso(voto()); z3, z1 = punti(w3), punti(w1); p15 = -scala(mossa(sera(), 19, 48)); u = z3 + .5 * p15; u[:, [2, 3]] = p15[:, [2, 3]]; S = {}
    for r in (.01, .0125): S[f"tre voti, 5, {r}"] = scheda(f"tre voti, 5, {r}", conto(in_quote(z3, V5, r), V5, 19, dentro=True))
    S["solo euro"] = scheda("solo euro, 5, .0125", conto(in_quote(z1, V5, .0125, servono=("EURUSD",)), V5, 19, dentro=True)); S["sette"] = scheda("tre voti + 15-17, 7, .0125", conto(in_quote(u, SETTE, .0125), SETTE, 19, dentro=True)); S["sette tre"] = scheda("tre voti, 7, .0125", conto(in_quote(z3, SETTE, .0125), SETTE, 19, dentro=True))
    S["spese doppie"] = scheda("tre voti, 5, .0125, spese doppie", conto(in_quote(z3, V5, .0125), V5, 19, mult=2)); print(pd.DataFrame(S).corr().round(2).to_string())
