"""Prova 140: esplorazione dell'abbinamento fra le societa' della 134 e i titoli dell'elenco vecchio (solo volumi e chiusure, nessun rendimento)."""
import pandas as pd
R = "/home/user/agentic_trading_system/stock/ricerca/"
e = pd.read_csv(R + "prova_134/dati/entita.csv", keep_default_na=False)
sc = e[e.scelta.astype(str) == "True"]
d = pd.read_csv(R + "prova_134/dati/giornalieri_all.csv.gz", parse_dates=["data"], usecols=["ent", "data", "c", "v", "vw"])
d = d[d.ent.isin(sc.ent)].drop_duplicates(["ent", "data"]).sort_values(["ent", "data"])
d["dol"] = d.v * d.vw.fillna(d.c)
d["mese"] = d.data.dt.to_period("M")
g = d.groupby(["ent", "mese"]).agg(v=("v", "sum"), c=("c", "last"), dol=("dol", "sum")).reset_index()
del d
o = pd.read_csv(R + "dati/mensili_tutti.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
o["mese"] = o.ora.dt.to_period("M")
o["dol_o"] = o.Volume * o.PrezzoMedio.fillna(o.Close)
o = o[["simbolo", "mese", "Volume", "Close", "dol_o"]]
al = sc[["ent", "alias"]].assign(simbolo=sc.alias.str.split()).explode("simbolo")
x = g.merge(al[["ent", "simbolo"]], on="ent").merge(o, on=["simbolo", "mese"])
x["rv"], x["rc"], x["rd"] = x.v / x.Volume, x.c / x.Close, x.dol / x.dol_o
x["ok"] = ((x.rv - 1).abs() < 0.02) | ((x.rc - 1).abs() < 0.005) | ((x.rd - 1).abs() < 0.03)
cov = x[x.ok][["ent", "mese"]].drop_duplicates().assign(cov=True)
g = g.merge(cov, on=["ent", "mese"], how="left")
u = g[g["cov"].isna()]
print("non coperti", len(u), "entita", u.ent.nunique(), "con dollari oltre 1 miliardo", (u.dol > 1e9).sum(), u[u.dol > 1e9].ent.nunique())
z = x[~x.ok].merge(u[["ent", "mese"]], on=["ent", "mese"])
z = z[z.dol > 1e9]
print("stesso simbolo, dati diversi", len(z), z.ent.nunique(), "dollari entro 3%", ((z.rd - 1).abs() < 0.03).sum())
print(z.sort_values("dol", ascending=False).drop_duplicates("ent").head(20)[["simbolo", "mese", "rv", "rc", "rd", "dol"]].to_string(index=False))

# stessa societa' sotto un altro simbolo (non fra gli alias): volume e chiusura uguali entro lo 0,2%
al_o = []
oo = {m: f for m, f in o.groupby("mese")}
uu = u[u.dol > 1e9]
for m, f in uu.groupby("mese"):
    q = oo.get(m)
    if q is None: continue
    y = f[["ent", "v", "c"]].merge(q, how="cross")
    y = y[((y.v / y.Volume - 1).abs() < 0.002) & ((y.c / y.Close - 1).abs() < 0.002)]
    al_o.append(y[["ent", "simbolo"]].assign(mese=m))
y = pd.concat(al_o)
print("coperti da un simbolo fuori dagli alias", len(y), y.ent.nunique())
print(y.drop_duplicates("ent").head(20).merge(e[["ent", "simbolo", "alias"]], on="ent", suffixes=("_vecchio", "_134")).to_string(index=False))
zz = z[~z.ok]
print("righe ancora diverse", len(zz), sorted(zz.simbolo.unique()))
