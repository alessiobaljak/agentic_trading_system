"""Prova 140: elenco delle societa' aggiunte nell'universo di V1, uscite o ancora quotate (controllo di D1 e D2)."""
import pandas as pd

from stock.ricerca.prova_140 import comune as co
from stock.ricerca.prova_140.prova import quotate

b, s = co.aggiunti("sviluppo")
u = co.universo("sviluppo", co.righe_mensili(s))
viva, senza = quotate("sviluppo", b)
n = u[u.simbolo.str.contains("~")].simbolo.value_counts()
fine = b.groupby("col").data.max()
d = pd.DataFrame({"col": n.index, "mesi": n.values, "quotata": [viva[c] for c in n.index], "senza": [c in senza for c in n.index],
                  "ultimo_sviluppo": [fine[c].date() for c in n.index]})
d.to_csv(co.QUI / "risultati" / "classi_aggiunti.csv", index=False)
print("societa'", len(d), "quotate", int(d.quotata.sum()), "senza abbinamento", int(d.senza.sum()))
print("senza:", d[d.senza].col.tolist()[:15])
print(d[d.quotata].head(30)[["col", "mesi"]].to_string(index=False, header=False).replace("\n", "; "))
print("uscite con dati fino a fine 2024:", [c.split("~")[0] for c in d[~d.quotata & (pd.to_datetime(d.ultimo_sviluppo) >= "2024-12-20")].col])
for x in ["ROKU", "AVB", "EQR", "QRVO", "TWTR", "ET", "CBOE", "WBD", "KVUE"]:
    print(x, d[d.col.str.startswith(x + "~")][["mesi", "quotata"]].values.tolist(), end="; ")
