"""8. Sull'elenco di partenza (per cui i 25 dati d'ingresso sono salvati): (a) V0/V1 con ognuno dei 5 semi del modello da solo; (b) dollari scambiati veri invece di quelli aggiustati
con i dividendi futuri (sguardo nel futuro minuscolo nella colonna «scambi»)."""
import joblib, warnings
from base import *
warnings.filterwarnings("ignore")
F = ["notte5", "giorno5", "notte21", "giorno21", "notte63", "giorno63", "notte252", "giorno252", "ultima_notte", "oggi", "ieri", "r5", "r21", "r252", "osc", "scambi", "vol", "max", "scarto", "dow", "lungo", "giu_r", "q15", "q30", "prezzo"]
b = pd.read_parquet(D + "p176d_barre.parquet", columns=["simbolo", "data", "dollari", "dol_a"], filters=[("data", ">=", pd.Timestamp("2017-10-01"))]).drop_duplicates(["simbolo", "data"]).sort_values(["simbolo", "data"])
gr = b.groupby("simbolo"); 
for c in ("dollari", "dol_a"): b[c + "_m"] = gr[c].transform(lambda s: s.rolling(21, min_periods=15).mean().shift(1))
b = b.rename(columns={"simbolo": "sim", "data": "g"})[["g", "sim", "dollari_m", "dol_a_m"]]; b = b[b.g >= "2018-01-01"]
L = []
for k, f in ((0, "p176_500_sviluppo.parquet"), (1, "p176_sviluppo.parquet")):
    x = pd.read_parquet(D + f, columns=["g", "sim"] + F, filters=[("g", ">=", pd.Timestamp("2018-01-01"))]); x[F] = x[F].astype("float32"); x["gr"] = k; L.append(x)
X = pd.concat(L, ignore_index=True).merge(b, on=["g", "sim"], how="left"); del b, L
p = lambda c: X.groupby(["g", "gr"])[c].rank().sub(1).div((X.groupby(["g", "gr"])[c].transform("count") - 1).clip(lower=1)).sub(.5)
ra, rv = p("dol_a_m"), p("dollari_m"); print("dollari noti %.1f%%; legame fra il posto salvato e il mio con i dollari aggiustati %.5f; fra aggiustati e veri %.5f, spostamento medio del posto %.4f, 99o %.3f" % (100 * rv.notna().mean(), np.corrcoef(ra[ra.notna()], X.scambi[ra.notna()])[0, 1], ra.corr(rv), (ra - rv).abs().mean(), (ra - rv).abs().quantile(.99)))
Xv = (X.scambi + (rv - ra).fillna(0)).astype("float32")
P = np.zeros((len(X), 6), "float64"); y = X.g.dt.year.to_numpy()
for a in range(2018, 2025):
    M = joblib.load(D + f"p176/v2_{a}.joblib"); r = y == a; A = X.loc[r, F].to_numpy("float32"); B = A.copy(); B[:, F.index("scambi")] = Xv[r]
    for s, m in enumerate(M): P[r, s] = m.predict(A); P[r, 5] += m.predict(B) / 5
Z, w = leggi("sviluppo"); O = X[["g", "sim"]].copy(); del X
for s in range(5): O[f"s{s+1}"] = P[:, s]
O["media"] = P[:, :5].mean(1); O["veri"] = P[:, 5]; Z = Z.merge(O, on=["g", "sim"], how="inner"); print("righe", len(Z), "punteggio salvato uguale al mio sull'elenco di partenza: scarto medio %.2e, uguali %.1f%%" % ((Z.media - Z.V2).abs().mean(), 100 * ((Z.media - Z.V2).abs() < 1e-9).mean())); c = tasso(w.index); nn = ~w.index.year.isin([2020, 2021])
for v, nt in (("V0", False), ("V1", True)):
    for k in ("V2", "media", "veri", "s1", "s2", "s3", "s4", "s5"): x, f = conto(Z, scelta(Z, 10, netto=nt, punti=k), 10, c=c); print(v, f"{k:6s}", riga(x), "senza 2020-21 %.1f%%" % ann(x[nn]), anni(x))
