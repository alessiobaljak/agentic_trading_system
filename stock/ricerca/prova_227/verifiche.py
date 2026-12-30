"""Prova 227: controlli del calcolo dopo il conto: V1 rifatta a parte per finestra (senza il motore), mosse estreme fra i titoli tenuti, scarto SPY.
    python3 -m stock.ricerca.prova_227.verifiche"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_227 import comune as C
from stock.ricerca.prova_227.controlli import prezzi
from stock.ricerca.prova_227.prova import N, scelte

P = prezzi(); R = C.ribilanci().set_index("segnale"); S = pd.read_csv(C.QUI / "risultati" / "candidati.csv", parse_dates=["g"])
x = pd.read_csv(C.QUI / "risultati" / "serie_V1.csv", index_col=0, parse_dates=True).rendimento
lordo, netto, estremi = [], [], []
for g, (L, Sh) in scelte(S).items():
    a, b = R.at[g, "entrata"], R.at[g, "scadenza"]; gambe = []
    for nomi in (L, Sh):
        rr = []
        for k in nomi:
            q = P[k].loc[a:b]; p = q.ch.where(q.ch > 0, q.raw)
            tot = p * q["all"] / q.raw; tot = tot.dropna()
            rr.append(tot.iloc[-1] / tot.iloc[0] - 1)
            m = tot.pct_change().abs().max()
            if m > 0.15:
                estremi.append((str(g.date()), k, round(float(m), 3)))
        gambe.append(np.mean(rr))
    lordo.append((g, gambe[0], gambe[1], gambe[0] - gambe[1])); netto.append(float((1 + x[a:b].iloc[1:]).prod() - 1))
T = pd.DataFrame(lordo, columns=["g", "lunghi", "corti", "differenza"]); T["conto_netto"] = netto
T.to_csv(C.QUI / "risultati" / "per_ribilancio.csv", index=False)
print("per ribilancio, media: lunghi %.5f corti %.5f differenza %.5f netto del conto %.5f" % tuple(T[["lunghi", "corti", "differenza", "conto_netto"]].mean()))
print("differenza lorda: in guadagno %d/36, deviazione %.4f, min %.4f max %.4f" % ((T.differenza > 0).sum(), T.differenza.std(), T.differenza.min(), T.differenza.max()))
print("correlazione rifatta a parte contro conto: %.4f" % T.differenza.corr(T.conto_netto))
print("mosse oltre 15% in un giorno fra i tenuti:", len(estremi), sorted(estremi, key=lambda z: -z[2])[:8])
c = contanti_giornalieri(x.index); print("contanti annuo medio %.4f" % (c.mean() * 252))
