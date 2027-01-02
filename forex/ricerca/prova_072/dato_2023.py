"""Prova 72: quanti giorni feriali hanno il prezzo delle 16:00 di Londra entro 5 minuti (tutti i giorni, non solo quelli di segnale)."""
import pandas as pd
from segnale import PRINCIPALE, SVILUPPO, Prezzi, londra16

for v, c in PRINCIPALE.items():
    P = Prezzi(c)
    g = SVILUPPO[SVILUPPO.month.isin([3, 4, 5])]
    s = pd.Series([not P.c_e(londra16(d)) for d in g], index=g)
    a = s.groupby(s.index.year).mean() * 100
    print(c, "mancanti marzo-maggio 2023 %:", round(a[2023], 1), "su", int((g.year == 2023).sum()), "giorni; altri anni al massimo", round(a.drop(2023).max(), 1))
