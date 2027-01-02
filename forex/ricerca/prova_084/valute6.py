"""Corone, peso, rand, fiorino, zloty, corona ceca, Singapore: entrata quando il loro mercato è aperto e costa meno, tenuta più lunga."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute5 import *

if __name__ == "__main__":
    V = voti("EURUSD"); v = ((V.att + V.prof + V["diff"]) / 3).to_numpy(); w = 1 / (1 + np.exp((v - .2) / .03)); P7 = ["EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"]; righe = {}
    for gr in (["SEK", "NOK"], ["SGD"], ["MXN", "ZAR"], ["PLN", "HUF", "CZK"], P7, ["EUR", "GBP", "JPY", "CHF", "CAD"]):
        for en in (19, 21, 2, 4, 6, 9, 11):
            b7 = Banco(P7, en=en); media = b7.mossa(w, 72, False).sum(1, keepdims=True) / 8; b = Banco(gr, en=en); z = -b.zeta(b.mossa(w, 72, False) - media)
            for te in (1, 3, 5): r = b.conto(z, te); m = misura(r[0]); righe[(",".join(gr), te, en)] = f"{m['t']:.1f}/{r[1].mean() / r[1].std() * np.sqrt(len(GG)):.1f}"
    print("t netto / t lordo"); print(pd.Series(righe).unstack()[[19, 21, 2, 4, 6, 9, 11]].to_string())
