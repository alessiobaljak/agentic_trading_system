"""Prova 271: le serie senza società hanno una gemella (stessa chiusura e volume) che la società ce l'ha? Senza rendimenti."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import legame
from stock.ricerca.prova_184.scarica import moduli

OUT = Path(__file__).resolve().parents[1] / "dati" / "p271"
M = pd.read_parquet(OUT / "mesi.parquet"); M["rango_dol"] = M.groupby("m").dol.rank(ascending=False)
k = M.groupby(["m", "c", "vol"]).cik.transform("count")
g = M[(M.rango_dol <= 900) & (M.c >= 5) & ~M.fondo & M.cik.isna()]
orfane = g[k.reindex(g.index) == 0].groupby("sim").size().sort_values(ascending=False)
m = moduli(); L = legame()
R = []
for s, n in orfane.items():
    x = m[m.sim == s]
    c = x.cik.value_counts().head(1)
    if len(c) and c.iloc[0] >= 5:
        cik = int(c.index[0]); altri = L[L.cik == cik].sim.unique().tolist()
        R.append((s, n, cik, int(c.iloc[0]), " ".join(altri[:4])))
pd.DataFrame(R, columns=["sim", "mesi", "cik", "moduli", "legate_a"]).to_csv(OUT / "diag_orfane.csv", index=False)
print("orfane", len(orfane), "con moduli", len(R))
print(" | ".join(f"{a}:{b}>{e}" for a, b, c, d, e in R[:100]))
print("senza moduli:", " ".join(f"{s}:{n}" for s, n in orfane.items() if s not in {r[0] for r in R})[:900])
