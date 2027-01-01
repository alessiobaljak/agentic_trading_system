"""Prove 28 e 29, versione A: le tre serie messe in fila, 2000-2024. Scrive tutti_gli_anni.csv (un anno per riga) e stampa i numeri d'insieme.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_029/tutti_gli_anni.py"""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
s = pd.concat([pd.read_csv(R / f, index_col=0, parse_dates=True)["netto"] for f in
               ("prova_029/serie_A.csv", "prova_028/serie_A_2013_2015.csv", "prova_028/serie_A.csv")])
assert s.index.is_unique and s.index.is_monotonic_increasing


def t_nw(x, L=20):
    v = x.to_numpy() - x.mean(); n = len(v); g = [v @ v / n] + [v[k:] @ v[:-k] / n for k in range(1, L + 1)]
    return x.mean() / np.sqrt((g[0] + 2 * sum((1 - k / (L + 1)) * g[k] for k in range(1, L + 1))) / n)


anni = s.groupby(s.index.year).agg(somma="sum", composto=lambda x: (1 + x).prod() - 1); anni.index.name = "anno"
anni.round(5).to_csv(R / "prova_029/tutti_gli_anni.csv")
c = (1 + s).cumprod(); n = len(anni); e = s[s != 0].sort_values(ascending=False); m = s.groupby(s.index.to_period("M")).sum(); k = s[s != 0].groupby(s[s != 0].index.to_period("M")).sum()
print("annuo", round((c.iloc[-1] ** (1 / n) - 1) * 100, 2), "discesa", round((c / c.cummax() - 1).min() * 100, 1), "t", round(t_nw(s), 2), "sharpe", round(s.mean() / s.std() * 260 ** .5, 2))
print("anni in perdita", list(anni.index[(anni <= 0).any(axis=1)]), "mesi in guadagno su 100:", round((m > 0).mean() * 100), "fra quelli con una decisione", round((k > 0).mean() * 100))
for q in (5, 10): print("senza i migliori", q, round((s.sum() - e.head(q).sum()) / n * 100, 2), "l'anno, somma")
x = s[~s.index.year.isin([2008, 2009])]; print("senza 2008 e 2009", round(x.sum() / (n - 2) * 100, 2), "t", round(t_nw(x), 2))
print("migliori", (e.head(5) * 100).round(1).to_dict()); print("peggiori", (e.tail(5) * 100).round(1).to_dict())
