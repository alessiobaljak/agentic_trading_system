"""Primo passo, senza rendimenti: caratteristiche, gemelle, segnali e conteggi; controllo «niente futuro»."""
import pickle, sys
import numpy as np
import pandas as pd
from forex.ricerca.prova_048.motore import *

F = {}
for c in TUTTE:
    F[c] = caratteristiche(c)
mesi = list(pd.date_range("2015-01-01", "2024-12-01", freq="MS"))
gem = gemelle(F, mesi)
# niente futuro: la scelta rifatta con i dati tagliati al primo del mese deve essere identica
diversi = provati = 0
for mese in (pd.Timestamp("2016-01-01"), pd.Timestamp("2018-07-01"), pd.Timestamp("2020-04-01"), pd.Timestamp("2023-11-01")):
    lim = (mese - EPOCA).days
    Ft = {c: {k: F[c][k][F[c]["giorni"] < lim] for k in ("giorni", "valido", "chiude")} for c in TUTTE}
    g2 = gemelle(Ft, [mese])
    for c in TUTTE:
        provati += 1
        diversi += int((gem.get((c, mese)) or (None,))[:2] != (g2.get((c, mese)) or (None,))[:2])
print("niente futuro: scelte rifatte", provati, "diverse", diversi)
S = {}; conta = {}
for nome, passo in (("15", 1), ("60", 4)):
    conta[nome] = {}
    S[nome] = [s for c in TUTTE for s in segnali(F, gem, c, passo, conta[nome]) if data_di(s["giorno"]) >= pd.Timestamp("2015-01-01")]
TMP.mkdir(parents=True, exist_ok=True)
pickle.dump(dict(F=F, gem=gem, S=S, conta=conta), open(TMP / "segnali.pkl", "wb"), protocol=4)
sv = [(c, m) for (c, m) in gem if m.year >= 2016]
print("coppie-mese con gemella 2016-2024:", len(sv), "su", 48 * 108)
print("coppie senza mai segnali:", [c for c in TUTTE if not any(s["x"] == c and data_di(s["giorno"]).year >= 2016 for s in S["15"])])
for nome in ("15", "60"):
    v = [s for s in S[nome] if data_di(s["giorno"]).year >= 2016]
    print(nome, "segnali l'anno: 28 =", round(sum(s["x"] in GRUPPO for s in v) / 9), "48 =", round(len(v) / 9),
          "| lato basso", sum(s["lato"] > 0 for s in v), "alto", sum(s["lato"] < 0 for s in v))
print("giorni validi mediani per anno (EURUSD):", int(F["EURUSD"]["valido"].sum() / 11))
