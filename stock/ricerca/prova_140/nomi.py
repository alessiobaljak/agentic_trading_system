"""Prova 140: i nomi di tutte le societa' aggiunte che entrano nell'universo (controllo a occhio dei fondi)."""
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_134 import scarica as sc
from stock.ricerca.prova_140 import comune as co

righe = []
for periodo in ("sviluppo", "chiuso"):
    if periodo == "chiuso":
        cg.attiva()
    b, s = co.aggiunti(periodo)
    u = co.universo(periodo, co.righe_mensili(s))
    if periodo == "chiuso":
        u = u[u.mese >= "2025-01-01"]
    e = pd.read_csv((co.P134 if periodo == "sviluppo" else co.QUI / "dati_chiuso") / "entita.csv", keep_default_na=False).set_index("ent")
    n = u[u.simbolo.str.contains("~")].simbolo.value_counts()
    ent = b.groupby("col")["ent"].first()
    for c, k in n.items():
        righe.append({"periodo": periodo, "col": c, "mesi": int(k), "nome": e.loc[ent[c], "nome"], "alias": e.loc[ent[c], "alias"]})
d = pd.DataFrame(righe)
d.to_csv(co.QUI / "risultati" / "nomi_aggiunti.csv", index=False)
d["s"] = d.col.str.split("~").str[0]
x = d.drop_duplicates("s")
sospetti = x[(x.nome == "") | x.nome.str.contains(r"trust|fund|etf|shares|index|etn|bitcoin|ether|notes|depositary|portfolio", case=False)]
print(len(x), "simboli;", len(sospetti), "da guardare")
for r in sospetti.itertuples():
    print(r.s, r.mesi, r.periodo[:3], "|", r.nome[:70])
