"""Prova 081: le tabelle per anno e per pezzo delle ricette salvate (legge i file scritti da `ricette.py`)."""
import math
import numpy as np, pandas as pd
from scipy import stats
from forex.ricerca import esame
from forex.ricerca.prova_081 import ricette as rc
S = {n: pd.read_csv(rc.QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"] for n in rc.RICETTE}; shs = [esame.sharpe(s) for s in S.values()]; r0 = esame.soglia_versioni(shs, len(S[1])) / math.sqrt(260)
print("legami fra ricette", pd.DataFrame(S).corr().round(2).to_dict())
for n, s in S.items():
    d = pd.read_csv(rc.QUI / f"giorni_ricetta_{n}.csv.gz", index_col=0, parse_dates=True); o = pd.read_csv(rc.QUI / f"operazioni_ricetta_{n}.csv.gz", parse_dates=["entrata", "uscita"]); v = s.to_numpy(); r = esame.sharpe(v) / math.sqrt(260); ne = esame.giorni_efficaci(v); den = math.sqrt(1 - stats.skew(v) * r + (stats.kurtosis(v) + 2) / 4 * r * r)
    print(f"=== ricetta {n}: probabilità", round(stats.norm.cdf((r - r0) * math.sqrt(ne - 1) / den), 3)); a = s.index.year; t = pd.DataFrame({"lordo": d.prezzo.groupby(a).sum() * 100, "differenza": d.differenza.groupby(a).sum() * 100, "scarto": d.scarto.groupby(a).sum() * 100, "notte+": d.notte_incassata.groupby(a).sum() * 100, "notte-": d.notte_pagata.groupby(a).sum() * 100, "netto composto": ((1 + s).groupby(a).prod() - 1) * 100, "operazioni": o.groupby(o.entrata.dt.year).size()})
    m = (1 + s).groupby([a, s.index.month]).prod() - 1; t["mesi+"] = (m > 0).groupby(level=0).sum(); c = s.groupby(a).apply(lambda x: ((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min()) * 100; t["discesa"] = c; print(t.round(1).to_string())
    for nome, x in (("2016 - giugno 2018", s[:"2018-06"]), ("luglio 2018 - 2020", s["2018-07":]), ("senza 20 febbraio - 15 aprile 2020", s[(s.index < "2020-02-20") | (s.index > "2020-04-15")])): print(f"   {nome}: l'anno {((1 + x).prod() ** (260 / len(x)) - 1) * 100:.1f}% Sharpe {esame.sharpe(x):.2f}")
    print("   operazioni: durata media giorni", round((o.uscita - o.entrata).dt.days.mean(), 1), "| lordo e netto medi in punti base", round(o.lordo_bp.mean(), 1), round(o.netto_bp.mean(), 1), "| comprate", round((o.lato > 0).mean() * 100), "% | coppie in guadagno", int((o.groupby("coppia").netto_conto.sum() > 0).sum()), "su", o.coppia.nunique(), "| rimandati", int(d.rimandati.sum()), "| leva media", round(d.leva.mean(), 2), "massima", round(max(d.leva.max(), d.leva_apertura.max()), 2))
