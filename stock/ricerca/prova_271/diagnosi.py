"""Prova 271: controlli sui dati, senza rendimenti."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.dati_comuni import elenco_titoli

OUT = Path(__file__).resolve().parents[1] / "dati" / "p271"
M = pd.read_parquet(OUT / "mesi.parquet"); nom = pd.read_parquet(OUT / "nomi.parquet"); e = elenco_titoli().set_index("simbolo")
M["rango_dol"] = M.groupby("m").dol.rank(ascending=False)
g = M[(M.rango_dol <= 700) & (M.c >= 5) & ~M.fondo]
for nome, x in (("senza società", g[g.cik.isna()]), ("con società senza numero", g[g.cik.notna() & g.az.isna()])):
    k = x.groupby("sim").size().sort_values(ascending=False); print(nome, "serie-mese", len(x), "serie", len(k))
    righe = [f"{s},{n},{x[x.sim == s].cik.iloc[0]},{str(e.nome.get(s, ''))[:40]}" for s, n in k.items()]
    (OUT / f"diag_{nome.split()[0]}_{nome.split()[1]}.csv").write_text("\n".join(righe))
    print(" ".join(f"{s}:{n}" for s, n in k.head(90).items()))
print("senza all, fra i 900 per dollari:", " ".join(sorted(M[(M.rango_dol <= 900) & M.ca.isna() & ~M.fondo].sim.unique())))
