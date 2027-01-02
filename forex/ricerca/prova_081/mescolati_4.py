"""Prova 081: il modello di solo prezzo con le misure di ogni valuta date a un'altra (valute scambiate a caso, sempre le stesse per tutta la prova), nella misura veloce. Spostare le misure
nel tempo qui non va bene: quelle lunghe, riportate indietro, conterrebbero i prezzi dopo."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.lab import prova, sh, CAL
p = rc.prezzi(); F = rc.misure_di_prezzo(p.reindex(rc.GG).ffill()); g = np.random.default_rng(81); veri = rc.misure_di_prezzo
def misura():
    w = rc.fra_valute(rc.modello(p.reindex(rc.GG).ffill())) / rc.volatilita(p.reindex(rc.GG).ffill()); w = w.sub(w.mean(axis=1), axis=0).fillna(0.0).ewm(halflife=8).mean(); x = prova(rc.al_rischio(w, p.reindex(rc.GG).ffill(), .10), "L"); return sh(x), (x.groupby(x.index.year).sum() > 0).sum()
v = misura(); R = []
for i in range(150):
    q = g.permutation(9)
    while (q == np.arange(9)).any(): q = g.permutation(9)
    G = {k: pd.DataFrame(f.to_numpy()[:, q], index=f.index, columns=f.columns) for k, f in F.items()}; rc.misure_di_prezzo = lambda _: G; R.append(misura())
R = np.array(R, float); print("vero", round(v[0], 2), "anni in guadagno", v[1], "| scambiate: media", R[:, 0].mean().round(2), "95", np.quantile(R[:, 0], .95).round(2), "max", R[:, 0].max().round(2), "sopra il vero", (R[:, 0] >= v[0]).sum(), "su", len(R), "| cinque anni su cinque:", (R[:, 1] == 5).sum())
