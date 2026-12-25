"""Difetto dei dati (AMBIGUITA 26): aste delle societa' uscite datate dopo l'ultima barra. Uso: python3 -m stock.ricerca.prova_188.aste_dopo"""
import glob
import pandas as pd
from stock.ricerca.prova_188 import prova as P

na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(P.CD / "aste_*.parquet")) if f[-18:-8] <= "2024-12-31"]).drop_duplicates(["sim", "g"])
b = pd.read_parquet(P.DATI / "p176d_barre.parquet", columns=["col", "data", "c_r"]); u = b.sort_values("data").groupby("col").last()
x = na[na.sim.str.contains("~") & na.ch.notna()]; x = x[x.g > x.sim.map(u.data)]
r = pd.DataFrame({"sim": x.sim, "g": x.g.dt.date, "ultima_barra": x.sim.map(u.data).dt.date, "chiusura_ultima_barra": x.sim.map(u.c_r), "asta_dopo": x.ch})
r["mossa"] = r.asta_dopo / r.chiusura_ultima_barra - 1; r.to_csv(P.RIS / "aste_dopo_l_ultima_barra.csv", index=False, float_format="%.4f"); print(r.to_string(index=False))
