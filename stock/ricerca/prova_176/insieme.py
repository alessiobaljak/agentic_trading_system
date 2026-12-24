"""Prova 176, versione V2 (REGOLE.md): il modello riaddestrato sui 1.500 titoli insieme (posti calcolati dentro ogni gruppo) e applicato a tutti. Uso: python3 -m stock.ricerca.prova_176.insieme anni 2018,2019 | conto [sviluppo|chiuso]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
RIS, DATI = Path(__file__).with_name("risultati"), Q.DATI; COL = ["g", "sim", "y", "nspy", "giorni", "giu"] + T.F


def dati500(et="sviluppo"):
    """I 500 grandi rifatti con le correzioni del revisore (fattore vero dei dividendi, prezzo minimo non aggiustato, asta anche se lontana dalla barra), come il gruppo 501-1.500."""
    from stock.ricerca import aste
    from stock.ricerca.prova_006 import prova as p6
    from stock.ricerca.prova_170 import prova as M0
    from stock.ricerca.prova_176.prova import finestre
    dev = et == "sviluppo"; P, spy, elig, _, _, P1 = Q.dati(et); u = p6.carica()[2]; ix = dict(index=elig.index, columns=elig.columns); G = aste.leggi_grezze(("grezze1500",) if dev else ("grezze1500", "grezze500c")).reindex(**ix)
    ins = pd.DataFrame(False, **ix); me = elig.index.to_period("M").to_timestamp()
    for m, x in u.groupby("mese"): ins.loc[me == pd.Timestamp(m), [c for c in x.simbolo if c in ins.columns]] = True
    elig = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); A = aste.pannelli(P, ("aste500",) if dev else ("aste500", "aste500c"), grezze=G); P1 = P1.reindex(**ix)
    Z, _ = M0.pannello(P, spy, elig, P1, A); Z = Z[Z.g >= ("2016-04-01" if dev else "2024-12-31")].reset_index(drop=True); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D: D.stack().reindex(mi).to_numpy(); p = lambda v: v.groupby(Z.g).rank(pct=True) - .5
    q = finestre("quarti" if dev else "quartic", {15: (28, 29, 1), 30: (13, 14, 1)}); Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
    for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k].reindex(**ix)) - 1), index=Z.index)).fillna(0)
    for k in T.F: Z[k] = Z[k].astype("float32")
    Z.to_parquet(DATI / f"p176_500_{et}.parquet"); print(Z.shape, Z.g.min().date(), Z.g.max().date(), round(len(Z) / Z.g.nunique()))


def leggi(et):
    a, b = (pd.read_parquet(DATI / f, columns=COL) for f in (f"p176_500_{et}.parquet", f"p176_{et}.parquet")); return pd.concat([a.assign(gr=0), b.assign(gr=1)], ignore_index=True)


def anni(L):
    from sklearn.ensemble import HistGradientBoostingRegressor
    B = leggi("sviluppo"); C = leggi("chiuso") if max(L) > 2024 else None
    if C is not None: B = pd.concat([B, C[C.g > B.g.max()]], ignore_index=True)
    y = B.g.dt.year
    for a in L:
        gt = np.sort(B.g[y < a].unique()); r = (y < a) & (B.g <= gt[-6]) & B.y.notna(); t = (B.y[r] - B.nspy[r]).clip(-.05, .05).to_numpy("float32"); X = B.loc[r, T.F].to_numpy("float32"); te = B[y == a]
        import joblib
        L5 = [HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t) for s in range(1, 6)]; joblib.dump(L5, DATI / "p176" / f"v2_{a}.joblib", compress=3); p = sum(m.predict(te[T.F].to_numpy("float32")) for m in L5) / 5
        te[["g", "sim", "y", "nspy", "giorni", "giu", "gr"]].assign(V2=p).to_parquet(DATI / f"p176_v2b_{a}.parquet"); print(a, len(X), flush=True)


def vietati():
    """Titoli attivi oggi su Alpaca che non sono facili da prendere in prestito (elenco del 24/12/2026): niente corti. Gli usciti dalla borsa non sono nell'elenco: ammessi, non si sa."""
    d = pd.read_csv(DATI / "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str); return set(d.symbol[d.easy_to_borrow != "True"])


def leggi_v2(et):
    Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p176_v2b_20*.parquet")))], ignore_index=True); return Z[(Z.g.dt.year <= 2024) == (et == "sviluppo")].reset_index(drop=True)


def conto(et="sviluppo"):
    Z = leggi_v2(et); no = Z.sim.isin(vietati()); Zs = Z.copy(); Zs.loc[no, "giu"] = -1.0          # sotto la soglia del divieto: mai allo scoperto, si passa al titolo dopo
    R, S, F = {}, {}, {}; pd.set_option("display.width", 240, "display.max_columns", 30)
    for n in (25, 50): F[f"V2 tutti {n}, corti possibili"] = (Q.posizioni(Zs, Zs.V2, n), n); F[f"V2 tutti {n}"] = (Q.posizioni(Z, Z.V2, n), n)
    for k, (f, n) in F.items(): S[k] = Q.rend(f, n)
    f, n = F["V2 tutti 25, corti possibili"]
    for e in (.5e-4, 1e-4, 2e-4, 5e-4): S[f"principale, +{1e4*e:g} pb per lato"] = Q.rend(f, 25, extra=e)
    S["principale, senza notti oltre 40%"] = Q.rend(f[f.y.abs().fillna(0) <= .4], 25); S["principale, solo lungo"] = Q.rend(f, 25, "L")
    for n, x in S.items(): R[n] = {**Q.riga(x), **{str(a): round(100 * v, 1) for a, v in x.groupby(x.index.year).sum().items()}}
    x = S["V2 tutti 25, corti possibili"]; w = Z.drop_duplicates("g").set_index("g").nspy.reindex(x.index).fillna(0); b = np.cov(x, w)[0, 1] / w.var(); r = x - b * w; print("principale: beta", round(b, 2), "oltre il mercato %", round(100 * r.mean() * 252, 1), "t", round(r.mean() / r.std() * len(r) ** .5, 2), "| grandi in mano", round((f.gr == 0).mean(), 2), "| titoli usati", f.sim.nunique())
    L = f.assign(r=f.lato * f.y.fillna(0)); print("pb per lato", (1e4 * L.groupby("lato").r.mean()).round(1).to_dict(), "| primi 10 titoli %", round(100 * L.groupby("sim").r.sum().nlargest(10).sum() / L.r.sum(), 1)); R = pd.DataFrame(R).T; R.to_csv(RIS / f"v2_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_v2_{et}.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())


if __name__ == "__main__" and sys.argv[1] == "dati500": dati500(*sys.argv[2:])
elif __name__ == "__main__": anni([int(x) for x in sys.argv[2].split(",")]) if sys.argv[1] == "anni" else conto(*sys.argv[2:])
