"""Prova 276: dopo il cancello, dove si perdono le società (nessun rendimento). Serve a escludere un errore del programma, non a cambiare il dizionario.
Uso: python3 -m stock.ricerca.prova_276.imbuto"""
import pandas as pd

from stock.ricerca.prova_276 import cancello as C, dati as P

T, simbolo, u, s, pesi, r, A, K, alti = C.prepara()
x = u[u.cik.notna()].copy()
x["cik"], x["data"] = x.cik.astype("int64"), x.data.astype("datetime64[ns]")
s["cik"], s["filed"] = s.cik.astype("int64"), s.filed.astype("datetime64[ns]")
x = pd.merge_asof(x.sort_values("data"), s.sort_values("filed")[["cik", "filed", "adsh", "sic", "nseg"]], left_on="data", right_on="filed", by="cik")
x = x[x.filed.notna() & (x.filed > x.data - pd.DateOffset(months=18)) & ~x.sic.isin(P.FONDI) & (x.c_r >= 5)]
x = x.sort_values("med", ascending=False).drop_duplicates(["data", "cik"])
x = x[(x.data >= "2016-03-01") & (x.data <= "2024-11-30")]
x = x[x.groupby("data").med.rank(ascending=False, method="first") <= 1500]
tot = r.groupby("adsh").value.sum()
quota = r[r.ind > 0].groupby("adsh").value.sum().reindex(tot.index).fillna(0) / tot
due = (r[r.ind > 0].groupby(["adsh", "ind"]).value.sum() / tot >= 0.10).groupby("adsh").sum().reindex(tot.index).fillna(0)
x["a_universo"] = 1
x["b_con_2_segmenti"] = (x.nseg >= 2).astype(int)
x["c_assegnati_70"] = ((x.nseg >= 2) & (x.adsh.map(quota) >= 0.7)).astype(int)
x["d_2_industrie"] = (x.adsh.isin(set(pesi))).astype(int)
t = x.groupby("data")[["a_universo", "b_con_2_segmenti", "c_assegnati_70", "d_2_industrie"]].sum()
t.to_csv(C.QUI / "imbuto.csv")
print(t.median().to_dict())
print("per anno (mediana):")
print(t.groupby(t.index.year).median().astype(int).T.to_string())
