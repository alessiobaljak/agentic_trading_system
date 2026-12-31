"""Prova 280: quante coppie (simbolo, meta' mese) non si legano. Uso: python3 -m stock.ricerca.prova_280.conta_legami"""
import numpy as np, pandas as pd
from stock.ricerca.prova_280.comune import *


def main():
    a = aggregati(); L = pd.read_parquet(C / "legame_cusip.parquet")
    b = barre(["col", "data"])
    b["mese"] = b.data.dt.year * 100 + b.data.dt.month
    ha = b[["col", "mese"]].drop_duplicates()
    a["mese"] = a.meta.str[:6].astype(int)
    x = a.merge(L[["cusip", "col"]], on="cusip").merge(ha, on=["col", "mese"])
    legati = x[["cusip", "sim", "meta"]].drop_duplicates().assign(ok=True)
    p = a[(a.prezzo >= 5) & (a.val >= 1e6)].merge(legati, on=["cusip", "sim", "meta"], how="left")
    p["ok"] = p.ok.eq(True)
    fx = (p.sim.str.len() == 5) & p.sim.str[-1].isin(["F", "Y"])
    print("popolazione", int((~fx).sum()), "non legate", round(float(1 - p.ok[~fx].mean()), 4))
    print("con i fuori borsa esteri", len(p), "non legate", round(float(1 - p.ok.mean()), 4))
    q = p[~fx & ~p.ok]
    print("per anno", (1 - p[~fx].groupby(p.meta.str[:4]).ok.mean()).round(3).to_dict())
    q.groupby("sim").agg(n=("meta", "size"), val=("val", "median"), prezzo=("prezzo", "median"), da=("meta", "min"), a=("meta", "max")).sort_values("n", ascending=False).to_csv(QUI / "non_legati.csv")
    print(q.groupby("sim").size().sort_values(ascending=False).head(30).index.tolist())


if __name__ == "__main__":
    main()
