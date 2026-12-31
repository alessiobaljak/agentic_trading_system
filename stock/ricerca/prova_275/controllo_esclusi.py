"""Prova 275: quali serie molto scambiate il filtro «azioni ordinarie americane» tiene fuori, per motivo, in un mese. Nessun rendimento."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S
from stock.ricerca.prova_275 import dati as X

D, G = X.D, X.G


def main():
    z = np.load(G / "tavole.npz")
    K = pd.DatetimeIndex(z["giorni"]); col = z["col"].astype(object); sim = pd.Series(z["simbolo"].astype(object), index=col)
    E = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondi = set(pd.read_csv(D.parent / "prova_272" / "fondi_esclusi.csv", keep_default_na=False).simbolo)
    U = pd.read_parquet(G / "universo.parquet", columns=["data", "col", "cik"])
    for g in (pd.Timestamp("2017-12-29"), pd.Timestamp("2021-12-31")):
        i = K.get_loc(g)
        d = pd.DataFrame(dict(data=g, col=col, r=z["r"][i], med=np.median(np.nan_to_num(z["d"][i - 62:i + 1]), axis=0)))
        d = S.attacca_serie(d[(d.r >= 5)].sort_values("med", ascending=False).head(2200))
        d["simbolo"] = d.col.map(sim); n = d.simbolo.map(E).fillna("")
        senza = d[d.cik.isna()]
        d = d[d.cik.notna()]
        nome = d.simbolo.isin(fondi) | n.reindex(d.index).str.contains(X.FONDO) | n.reindex(d.index).str.contains(X.RICEVUTA)
        est, _ = X.straniere([g], d.cik.astype(int).unique())
        stra = ~nome & d.cik.astype(int).isin(est[g])
        print(str(g.date()), "senza società", len(senza), senza.simbolo.head(25).tolist())
        print("   fuori per nome", int(nome.sum()), "| fuori come estere", int(stra.sum()), d[stra].simbolo.head(45).tolist())


if __name__ == "__main__":
    main()
