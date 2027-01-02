"""Regola SEC 201 su tutti i corti: limite minimo certo dalle aperture e chiusure (il minimo del giorno non c'e' per l'84% dei titoli), tarato dove il minimo c'e'."""
import sys, glob
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
t = pd.read_parquet(b.TMP / "titoli_aste.parquet"); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); m, _ = b.somma_v0(notti); Y = notti.year
S = set(t.sim[t.lato < 0]); L = []
for f in sorted(glob.glob(str(b.DATI / "p167" / "all_*.csv.gz"))):
    d = pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str}, keep_default_na=False, na_values=[""]); L.append(d[d.simbolo.isin(S)])
p = pd.concat(L).rename(columns={"simbolo": "sim"}); p["g"] = pd.to_datetime(p.ora.astype(str).str[:10])
B = pd.read_parquet(b.DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a"]); B = B[B.col.isin(S)].rename(columns={"col": "sim", "data": "g", "o_a": "Open", "c_a": "Close"})
p = pd.concat([p[["sim", "g", "Open", "Close"]], B]).drop_duplicates(["sim", "g"]).sort_values(["sim", "g"]); pr = p.groupby("sim").Close.shift(1)
p["cert"] = np.minimum(p.Open, p.Close) / pr - 1; p["cert_ieri"] = p.groupby("sim").cert.shift(1); p["apre"] = p.Open / pr - 1
t = t.merge(p[["sim", "g", "apre", "cert_ieri"]], on=["sim", "g"], how="left"); cc = t.lato < 0
print("corti con dati", round(t.cert_ieri[cc].notna().mean(), 3))
oggi = (t.apre <= -.10) | (t.giu <= -.10); ieri = t.cert_ieri <= -.10; d = cc & (oggi | ieri)
con = cc & t.scende.notna() & t.ieri.notna(); vero = (t.scende <= -.10) | (t.ieri <= -.10)
print("dove il minimo c'e':", int(con.sum()), "corti; divieto vero", int((con & vero).sum()), "visto con aperture e chiusure", int((con & d).sum()))
fa = {"m=1": t.mm == 1, "1-1,5": (t.mm > 1) & (t.mm <= 1.5), "m>1,5": t.mm > 1.5, "m=1,9": t.mm >= 1.9}
print("corti sotto divieto (limite minimo):", int(d.sum()), {n: round(100 * d[cc & i].mean(), 1) for n, i in fa.items()}, "% | marzo 2020", round(100 * d[cc & (t.g.dt.to_period('M') == '2020-03')].mean(), 1), "%; notti peggiori", d.groupby(t.g).sum().nlargest(6).to_dict())
d2 = d | (cc & vero.fillna(False))
k1 = pd.Series(1.0, index=notti); fi = pd.Series(m.mean(), index=notti)
# se la vendita non riesce restano i comprati scoperti: si conta il conto senza quei corti
for n, mm in (("V0", m), ("originale", k1), ("fissa", fi)):
    for e in (0, 1e-4, 2e-4):
        x = b.rifai(t, mm, c, e, maschera=~d2.to_numpy())[0]; print(f"senza i corti sotto divieto {n:9s} +{1e4*e:g} pb: annuo {100*b.annuo(x):.2f} discesa {100*b.discesa(x):.2f} t {b.t_robusto(x-c):.2f} senza 20-21 {100*b.annuo(x[~Y.isin([2020,2021])]):.2f} oltre interessi {[round(z,1) for z in b.anni(x-c).values()]}")
r = t[cc].assign(div=d2[cc], r=-1e4 * t.y.fillna(0)); print("corto medio pb: sotto divieto", round(r[r["div"]].r.mean(), 1), "altri", round(r[~r["div"]].r.mean(), 1))
t["divieto"] = d2; t.to_parquet(b.TMP / "titoli_aste.parquet")
