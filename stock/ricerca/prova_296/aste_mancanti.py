"""Prova 296: quanti casi restano senza asta (nessun rendimento). Uso: python3 -m stock.ricerca.prova_296.aste_mancanti"""
import numpy as np, pandas as pd

from stock.ricerca.serie_complete import barre
from stock.ricerca.prova_296.casi import calendario
from stock.ricerca.prova_296.dati import D, QUI


def aste():
    """Aste per serie (col, g): quelle per simbolo, sostituite da quelle ripescate con asof."""
    s = pd.read_csv(D / "serie.csv", keep_default_na=False)
    a = pd.concat([pd.read_parquet(f) for f in sorted((D / "aste").glob("b_*.parquet"))]).drop_duplicates(["sim", "g"])
    m = s.merge(a.rename(columns={"sim": "simbolo"}), on="simbolo")
    r = [pd.read_parquet(f) for f in sorted((D / "aste").glob("r_*.parquet"))]
    if r:
        r = pd.concat(r).drop(columns="sim").drop_duplicates(["col", "g"]).merge(s, on="col")
        m = pd.concat([r, m]).drop_duplicates(["col", "g"], keep="first")
    return m[["col", "g", "ap", "ch"]], a[a.sim == "SPY"].set_index("g")[["ap", "ch"]]


def main():
    K = calendario(); prec = pd.Series(K[:-1], index=K[1:])
    u = pd.read_parquet(D / "universo.parquet"); u["ieri"] = u.data.map(prec)
    a, spy = aste()
    b = barre(["col", "data", "c_r"]); b = b[b.col.isin(set(u.col))]
    u = u.merge(a[["col", "g", "ch"]].rename(columns={"g": "ieri"}), on=["col", "ieri"], how="left")
    u = u.merge(a[["col", "g", "ap"]].rename(columns={"g": "data"}), on=["col", "data"], how="left")
    u = u.merge(b.rename(columns={"data": "ieri", "c_r": "barra"}), on=["col", "ieri"], how="left")
    chiusa = (u.ch / u.barra - 1).abs() <= 0.10; aperta = u.ap > 0
    u["valida"] = chiusa & aperta
    nomi = {"V1": u.ordinaria / u.prima >= 0.005, "V2": u.ordinaria / u.prima >= 0.01}
    nomi["V3"] = nomi["V1"] | (u.speciale / u.prima >= 0.02)
    for n, m in nomi.items():
        x = u[m & ~u.spezzata]
        print(n, "casi", len(x), "senza asta", int((~x.valida).sum()), round(float((~x.valida).mean()), 4),
              "| chiusura mancante", int(x.ch.isna().sum()), "| chiusura lontana dalla barra", int((x.ch.notna() & x.barra.notna() & ((x.ch / x.barra - 1).abs() > 0.10)).sum()),
              "| senza barra ieri", int(x.barra.isna().sum()), "| apertura mancante", int((~(x.ap > 0)).sum()))
    s = spy.reindex(K)
    print("SPY giorni", len(K), "senza apertura", int((~(s.ap > 0)).sum()), "senza chiusura", int((~(s.ch > 0)).sum()))


if __name__ == "__main__":
    main()
