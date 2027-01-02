"""Prova 83, controllo: lo stesso programma fermato a una data precedente (tutti i dati tagliati li') da' la stessa serie fino a quella data. Cosi' la ricetta va da sola su qualunque anno e non guarda avanti."""
import sys
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
fine = pd.Timestamp(sys.argv[1]); assert fine <= ar.FINE
ar.FINE, ar.DOPO = fine, fine + pd.Timedelta(days=1); ar.ANNI, ar.STORIA = range(2016, fine.year + 1), range(2013, fine.year + 1)
from forex.ricerca.prova_083 import ricette as rc
for N, C in rc.RICETTE.items():
    D = {p: rc.prezzi(p, C["ora"]) for p in C["coppie"]}; s = rc.conto(C, D); v = pd.read_csv(rc.QUI / f"serie_ricetta_{N}.csv", index_col=0, parse_dates=True).netto.reindex(s.index); d = (s - v).abs(); print(f"ricetta {N}: fermata al {fine.date()}, {len(s)} giorni, differenza massima {d.max():.2e}, primo giorno diverso {d[d > 1e-9].index.min()}")
