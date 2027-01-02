"""Altre valute con lo stesso segnale: ognuna contro la media delle principali, da sola."""
import sys, numpy as np, pandas as pd
import forex.ricerca.prova_084.valute1 as v1
from forex.ricerca.prova_084.valute1 import *

v1.VAL.update({"SGD": ("USDSGD", -1), "MXN": ("USDMXN", -1), "ZAR": ("USDZAR", -1), "PLN": ("USDPLN", -1), "HUF": ("USDHUF", -1), "CZK": ("USDCZK", -1), "TRY": ("USDTRY", -1), "DKK": ("USDDKK", -1)})

if __name__ == "__main__":
    V = voti("EURUSD"); v = ((V.att + V.prof + V["diff"]) / 3).to_numpy(); w = 1 / (1 + np.exp((v - .2) / .03)); b7 = Banco(); m7 = b7.mossa(w, 72, False); media = m7.sum(1, keepdims=True) / 8
    for x in ("EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD", "SEK", "NOK", "SGD", "MXN", "ZAR", "PLN", "HUF", "CZK"):
        for en in (19,):
            b = Banco([x], en=en); z = -b.zeta(b.mossa(w, 72, False) - media); scrivi(x + " contro media", b.conto(z, 1, rischio=.004)); 
    for gruppo in (["SEK", "NOK"], ["SEK", "NOK", "SGD"], ["SGD", "MXN", "ZAR", "PLN", "HUF", "CZK", "SEK", "NOK"]):
        b = Banco(b7.val + gruppo); mm = b.mossa(w, 72, False); z = -b.zeta(mm - media); scrivi("7 + " + ",".join(gruppo), b.conto(z, 1)); z2 = z * np.where(np.abs(z) > 1, 1, 0); scrivi("   solo |z|>1", b.conto(z2, 1))
