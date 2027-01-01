"""Prova 328: aste di chiusura di SPY e IWM negli stessi giorni.  Uso: python3 -m stock.ricerca.prova_328.scarica_fondi"""
import pandas as pd
from stock.ricerca.prova_328.comune import D
from stock.ricerca.prova_328.scarica import aste

giorni = sorted(set(pd.read_csv(D / "aste.csv").giorno))
R = []
for g in giorni:
    x = aste(["SPY", "IWM"], pd.Timestamp(g))
    R += [(g, s, x.get(s)) for s in ("SPY", "IWM")]
pd.DataFrame(R, columns=["giorno", "simbolo", "asta"]).to_csv(D / "aste_fondi.csv", index=False)
print("righe", len(R), "senza", sum(1 for r in R if r[2] is None))
