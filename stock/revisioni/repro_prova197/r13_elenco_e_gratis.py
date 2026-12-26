"""13. (a) L'elenco del mese usa prezzi aggiustati con frazionamenti e dividendi FUTURI (prezzo almeno 5 $ e scambi): quanti titoli cambiano con i prezzi veri di allora. (b) Righe del piano gratuito."""
from base import *
b = pd.read_parquet(D + "p176d_barre.parquet", columns=["col", "mese", "data", "dollari", "dol_a", "c_r", "c_a"], filters=[("data", ">=", pd.Timestamp("2017-11-01"))]).sort_values(["col", "data"])
m = b.groupby(["col", "mese"], observed=True).agg(d=("dollari", "sum"), da=("dol_a", "sum"), r=("c_r", "last"), a=("c_a", "last")).reset_index(); m["mese"] = m.mese.astype(str); e = pd.read_csv(D + "p176d/elenco.csv", dtype={"simbolo": str}, keep_default_na=False); e["prima"] = (pd.PeriodIndex(e.mese.str[:7], freq="M") - 1).astype(str); m["base"] = m.col.str.split("~").str[0]; e["base"] = e.simbolo.str.split("~").str[0]
q = []
for k, x in m.groupby("mese"):
    y = set(e[e.prima == k].base)
    if not y: continue
    v = set(x[x.r >= 5].nlargest(len(y), "d").base); a = set(x[x.a >= 5].nlargest(len(y), "da").base); esclusi = x[(x.r >= 5) & (x.a < 5)]; dentro = set(esclusi.base) & v; q.append((k[:4], len(y), len(y & a) / len(y), len(y & v) / len(y), len(dentro)))
q = pd.DataFrame(q, columns=["anno", "n", "uguali_aggiustati", "uguali_veri", "esclusi_per_prezzo_futuro"]); print(q.groupby("anno").mean().round(3).to_string())
for et in FILE:
    Z, w = leggi(et); c = tasso(w.index)
    for v, nt in (("V0", False),):
        f = scelta(Z, 10, K=1e4, netto=nt)
        for nome, es in (("a", 0), ("b", 18e-4)): x, _ = conto(Z, f, 10, K=1e4, c=c, az=0, entra=4.4e-4, esce=es); print(et, "piano gratuito", nome, riga(x))
