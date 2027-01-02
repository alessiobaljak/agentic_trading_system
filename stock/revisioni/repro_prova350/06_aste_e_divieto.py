"""Domanda 6: quote ordinate contro azioni scambiate in asta; vendite sotto la regola SEC 201 (calo del 10% oggi o ieri)."""
import sys, glob
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
pd.set_option("display.width", 250, "display.max_columns", 40)
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); m, _ = b.somma_v0(notti); Y = notti.year; sp = b.spy(notti)
S = set(t.sim)
A = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ap", "ap_n", "ch", "ch_n"]).query("sim in @S") for k in ("aste500", "aste1500") for f in sorted(glob.glob(str(b.DATI / k / "*.parquet")))])
A["g"] = pd.to_datetime(A.g); A = A.sort_values("ch_n", na_position="first").drop_duplicates(["sim", "g"], keep="last")
cal = pd.DatetimeIndex(sorted(set(A.g) & set(pd.read_csv(b.DATI / "SPY.csv", parse_dates=["Date"]).Date))); dopo = pd.Series(cal[1:], index=cal[:-1])
t["mm"] = t.g.map(m); t["q"] = np.floor(t.mm * 200 / (t.P1 * 1.01)); t["val"] = t.q * t.ch
t = t.merge(A[["sim", "g", "ch_n"]], on=["sim", "g"], how="left"); t["g1"] = t.g.map(dopo); t = t.merge(A[["sim", "g", "ap_n"]].rename(columns={"g": "g1"}), on=["sim", "g1"], how="left")
print("posizioni con la grandezza dell'asta di chiusura", round(t.ch_n.notna().mean(), 3), "e d'apertura", round(t.ap_n.notna().mean(), 3))
print("notti per fascia di m:", pd.cut(m, [0, 1, 1.5, 1.8999, 2]).value_counts().to_dict())
eq = (1 + b.rifai(t, m, c)[0]).cumprod().shift(1).fillna(1); t["capit"] = t.g.map(eq)
for nome, fatt in (("conto 10.000 $", 1.0), ("conto che si compone da 10.000 $", t.capit), ("100.000 $", 10.0), ("1.000.000 $", 100.0)):
    for fascia, i in (("tutte", t.mm > 0), ("m=1", t.mm == 1), ("m>1,5", t.mm > 1.5), ("m=1,9", t.mm >= 1.9)):
        R = []
        for col in ("ch_n", "ap_n"):
            p = ((t.q * fatt) / t[col])[i & t[col].notna()]; R.append(f"{col}: mediana {100*p.median():.3f}% 99° {100*p.quantile(.99):.2f}% sopra 5% {100*(p>.05).mean():.2f}% sopra 20% {100*(p>.2).mean():.2f}% massimo {100*p.max():.0f}%")
        print(f"{nome:34s} {fascia:6s}", " | ".join(R))
v = t[t.mm >= 1.9]; print("m=1,9: quote per ordine, mediana e massimo", v.q.median(), v.q.max(), "| valore mediano", round(v.val.median()), "massimo", round(v.val.max()), "| asta di chiusura in $ mediana", round((v.ch_n * v.ch).median()), "5° percentile", round((v.ch_n * v.ch).quantile(.05)), "| apertura mediana", round((v.ap_n * v.ch).median()), "5°", round((v.ap_n * v.ch).quantile(.05)))
# senza le posizioni oltre l'1% e il 5% dell'asta (una delle due)
part = np.maximum(t.q / t.ch_n, t.q / t.ap_n)
for l in (.05, .01): x = b.rifai(t, m, c, maschera=~(part > l).to_numpy())[0]; print("senza posizioni oltre", l, "di una delle due aste:", int((part > l).sum()), "posizioni; V0", round(100 * b.annuo(x), 2), {a: round(z, 1) for a, z in b.anni(x).items()})
# spostamento del prezzo: legge della radice, costo = k * oscillazione di un giorno * radice(partecipazione all'asta); tutto sulle dimensioni vere
# ---- regola SEC 201
B = pd.read_parquet(b.DATI / "p176d_barre.parquet", columns=["col", "data", "l_a", "c_a"]); B = B[B.col.isin(S)].sort_values(["col", "data"]).drop_duplicates(["col", "data"])
B["scende"] = B.l_a / B.groupby("col").c_a.shift(1) - 1; B["ieri"] = B.groupby("col").scende.shift(1)
t = t.merge(B[["col", "data", "scende", "ieri"]].rename(columns={"col": "sim", "data": "g"}), on=["sim", "g"], how="left")
print("minimi trovati nelle barre p176d:", round(t.scende.notna().mean(), 3)); t.drop(columns=["q", "val"]).to_parquet(b.TMP / "titoli_aste.parquet")
# quanti corti sotto il divieto, e il conto se quelle vendite si saltano (oppure: meta' delle volte riescono)
c1 = t.lato < 0; oggi = t.scende <= -.10; ieri = t.ieri <= -.10; d = c1 & (oggi | ieri)
print("corti:", int(c1.sum()), "con minimo noto", round(t.scende[c1].notna().mean(), 3), "| sotto divieto oggi", int((c1 & oggi).sum()), "ieri", int((c1 & ieri & ~oggi).sum()), "| per fascia di m:", {n: round(d[c1 & i].mean(), 3) for n, i in (("m=1", t.mm == 1), ("1-1,5", (t.mm > 1) & (t.mm <= 1.5)), ("m>1,5", t.mm > 1.5), ("m=1,9", t.mm >= 1.9))})
k1 = pd.Series(1.0, index=notti); fi = pd.Series(m.mean(), index=notti)
for nome, ma in (("tutte", None), ("senza i corti sotto divieto (oggi o ieri)", ~d.to_numpy()), ("senza i corti sotto divieto di ieri", ~(c1 & ieri).to_numpy())):
    for n, mm in (("V0", m), ("originale", k1), ("fissa", fi)):
        x = b.rifai(t, mm, c, maschera=ma)[0]; x1 = b.rifai(t, mm, c, 1e-4, maschera=ma)[0]
        print(f"{nome:44s} {n:9s} annuo {100*b.annuo(x):6.2f} discesa {100*b.discesa(x):6.2f} t {b.t_robusto(x-c):.2f} senza 20-21 {100*b.annuo(x[~Y.isin([2020,2021])]):5.2f} oltre interessi {[round(z,1) for z in b.anni(x-c).values()]} | +0,01%: {100*b.annuo(x1):.2f} t {b.t_robusto(x1-c):.2f} {[round(z,1) for z in b.anni(x1-c).values()]}")
r = t[c1].assign(div=d[c1], g_=-1e4 * t.y.fillna(0)); print("guadagno medio del corto pb: sotto divieto", round(r[r["div"]].g_.mean(), 1), "altri", round(r[~r["div"]].g_.mean(), 1))
