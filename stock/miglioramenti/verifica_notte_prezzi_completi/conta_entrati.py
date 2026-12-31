"""Chi entra e chi esce dall'universo del mese con le barre mensili in più, e come sono coperti i giorni di chi entra. Nessun rendimento."""
import pandas as pd
from stock.miglioramenti.verifica_notte_prezzi_completi import conta as C

e = C.nuove(); u, _ = C.universo_nuovo(e)
v = pd.read_csv(C.D / "p176d" / "elenco.csv", parse_dates=["mese"], keep_default_na=False)
kn, kv = set(zip(u.mese, u.simbolo)), set(zip(v.mese, v.simbolo))
for nome, k in (("entrati", kn - kv), ("usciti", kv - kn)):
    s = pd.Series([b.split("~")[0] for _, b in k]).value_counts()
    print(nome, len(k), "| fra i 31:", sum(b in set(e.sim) for _, b in k), "|", s.head(14).to_dict())
g = pd.read_csv(C.QUI / "giorni_idonei.csv", parse_dates=["data"])
g["mese"] = g.data.dt.to_period("M").dt.to_timestamp()
entrati = kn - kv
g["nuovo"] = [(m, s) in entrati for m, s in zip(g.mese, g.sim)]
print("giorni idonei nei mesi entrati:", g[g.nuovo].groupby(["sim", "come"]).size().to_dict())
print("mancanti nei mesi gia in elenco:", int((~g.nuovo & (g.come == "manca")).sum()), "| nei mesi entrati:", int((g.nuovo & (g.come == "manca")).sum()))
