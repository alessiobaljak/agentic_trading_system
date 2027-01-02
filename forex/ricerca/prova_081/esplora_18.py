"""Prova 081, diciottesimo giro: dopo un grande movimento si continua? Soglie, durate, memoria della volatilità, contro dollaro o contro la media, solo dollaro comune."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella
R = []; P = prezzi(11); SENZA = [c for c in VAL if c not in ("TRY",)]
def scossa(x, so, L, mem=60, tetto=1.0):
    m = x.diff(); s = m / m.rolling(mem, min_periods=20).std().shift(1); e = np.sign(s).where(s.abs() > so, 0.0); return e.rolling(L, min_periods=1).sum().clip(-tetto, tetto)
for cn, c in (("g10", G10), ("senza lira", SENZA), ("em", [x for x in EM if x != "TRY"])):
    for so in (1.5, 2.0, 2.5, 3.0):
        for L in (1, 3, 5, 10): R.append(riga(f"sé {cn} s{so} g{L}", scossa(P[c], so, L) / 3))
dol = -P[G10].mean(axis=1)
for so in (1.0, 1.5, 2.0, 2.5):
    for L in (1, 2, 3, 5, 10): s = scossa(dol, so, L); R.append(riga(f"dollaro comune s{so} g{L}", pd.DataFrame({c: -s / 9 for c in G10})))
for so in (1.5, 2.0, 2.5):
    for L in (3, 5, 10): rel = P[G10].sub(P[G10].mean(axis=1), axis=0); w = scossa(rel, so, L) / 3; R.append(riga(f"relativo s{so} g{L}", w.sub(w.mean(axis=1), axis=0)))
for n in ("XAUUSD", "SPXUSD", "BCOUSD"):
    for so in (1.5, 2.0, 2.5):
        for L in (3, 10): s = scossa(sg.materie(n), so, L); R.append(riga(f"{n} s{so} g{L} europa e yen", pd.DataFrame({c: s / 4 for c in ("EUR", "GBP", "CHF", "JPY")}))); 
d = pd.DataFrame(R); print("provate", len(d)); print(d.sort_values("netto", ascending=False).head(25).round(2).set_index("nome").to_string()); print(d.netto.describe().round(2).to_dict())
