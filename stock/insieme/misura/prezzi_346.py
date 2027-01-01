"""Quante posizioni della 176 si comprano a quote intere a ogni quota del conto da 10.000 $ (2018-2024, solo prezzi e scelte). PYTHONPATH=. python3 stock/insieme/misura/prezzi_346.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, pulita

QUI = Path(__file__).resolve().parent
Z = pulita(pd.read_parquet(TAV["sviluppo"]))
Z = Z[pd.to_datetime(Z.g) <= vault.FINE_SVILUPPO]
f = Q.posizioni(Z, Z.V2, 25)
R = []
for quota in (0.25, 0.5, 0.75, 1.0):
    fetta = 10_000 * quota / 2 / 25
    n = np.floor(fetta / (f.P1 * 1.01))
    v = n * f.ch
    for nome, mask in (("comprati", f.lato > 0), ("venduti", f.lato < 0)):
        R.append({"quota_176": quota, "lato": nome, "fetta_dollari": fetta, "titoli_non_apribili": float((n[mask] == 0).mean()), "gamba_davvero_investita": float(v[mask].sum() / (fetta * mask.sum()))})
t = pd.DataFrame(R)
t.round(3).to_csv(QUI / "346_prezzi_176.csv", index=False)
print(t.round(3).to_string(index=False))
