"""Controllo dell'allineamento (non e' una versione): legame medio di giorno in giorno fra previsione e rendimento, per posto. Uso: python3 -m stock.ricerca.prova_188.diagnosi"""
import numpy as np, pandas as pd
from stock.ricerca.prova_188 import prova as P

Z = pd.read_parquet(P.D / "righe_completo.parquet", columns=["g", "sim", "y"]); c = pd.read_parquet(P.D / "tc.parquet"); n = len(Z)
i, j = c.index.get_indexer(Z.g), c.columns.get_indexer(Z.sim)
for H in (1, 3, 5): Z[f"cc{H}"] = (c.shift(-H) / c - 1).to_numpy()[i, j]
Z["giorno_dopo"] = (1 + Z.cc1) / (1 + Z.y) - 1; Z["notte"] = Z.y
R = []
for nome in ("NOTTE", "H1", "H3", "H5"):
    Z["p"] = P.previsioni(nome, 1, n); r = Z.groupby("g")[["p", "cc1", "cc3", "cc5", "notte", "giorno_dopo"]].rank()
    r = r - r.groupby(Z.g).transform("mean"); num = r.mul(r.p, axis=0).groupby(Z.g).sum(); den = (r ** 2).groupby(Z.g).sum(); ic = num.div(np.sqrt(den.mul(den.p, axis=0)))
    R.append(dict(modello=nome, **{k: float(ic[k].mean()) for k in ("notte", "giorno_dopo", "cc1", "cc3", "cc5")}))
R = pd.DataFrame(R); R.to_csv(P.RIS / "legame_previsioni.csv", index=False, float_format="%.4f"); print(R.round(4).to_string(index=False))
