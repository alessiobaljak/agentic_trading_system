"""Conto del controllo `completo_sviluppo.py` (2018-2024 con le societa' mancanti)."""
import glob
import joblib
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.completo_sviluppo import C, DATI, E, RIS
from stock.ricerca.prova_176.prova import finestre


def nuove(k, coppie):
    out = {c: [] for c in coppie}
    for f in sorted(glob.glob(str(C / f"{k}_*.parquet"))):
        d = pd.read_parquet(f); g = pd.Timestamp(f[-18:-8]); d["pv"] = d.vw.astype(float) * d.v
        for c, (x, y, n) in coppie.items(): z = d[(d["min"] >= x) & (d["min"] <= y)].groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); z = z[z.n >= n]; out[c].append((z.pv / z.v).rename(g))
    return {c: pd.DataFrame(v) for c, v in out.items()}


def conto():
    pd.set_option("display.width", 240, "display.max_columns", 30); u = pd.read_csv(E, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); S = set(u.simbolo); b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"]); b = b[b.col.isin(S)]
    v = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz")))]); v = v[v.simbolo.isin(S)]; v["ora"] = pd.to_datetime(v.ora.astype(str).str[:10]); n = b.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"}); d = pd.concat([v, n[["simbolo", "ora", "Open", "Close", "Volume"]]]).drop_duplicates(["ora", "simbolo"])
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); K = spy.index; P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close", "Volume")}; col = P["Close"].columns; ix = dict(index=K, columns=col); del d, v
    G = aste.leggi_grezze(("grezze1500",)).reindex(**ix).combine_first(b.pivot(index="data", columns="col", values="c_r").reindex(**ix)); orig = aste.leggi; na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(C / "aste_*.parquet"))]).drop_duplicates(["sim", "g"])
    aste.leggi = lambda cart: {k: x.reindex(index=x.index.union(K)).combine_first(na.pivot(index="g", columns="sim", values=k)) for k, x in orig(cart).items()}
    try: A = aste.pannelli(P, ("aste1500", "aste500"), grezze=G)
    finally: aste.leggi = orig
    P1 = Q.leggi1545().reindex(**ix).combine_first(finestre("ore1545_1500", {"p": (40, 44, 2)})["p"].reindex(**ix)).combine_first(nuove("p1", {"p": (40, 44, 2)})["p"].reindex(**ix)); cq = {15: (28, 29, 1), 30: (13, 14, 1)}; q0, q1, q2 = finestre("quarti", cq), finestre("quarti_1500", cq), nuove("q", cq); q = {k: q0[k].reindex(**ix).combine_first(q1[k].reindex(**ix)).combine_first(q2[k].reindex(**ix)) for k in cq}; me = K.to_period("M").to_timestamp(); L = []
    for gr in (500, 1500):
        ins = pd.DataFrame(False, **ix)
        for m, y in u[u.gruppo == gr].groupby("mese"): ins.loc[me == m, [s for s in y.simbolo if s in col]] = True
        el = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); Z, _ = M0.pannello(P, spy, el, P1, A); Z = Z[Z.g >= "2018-01-01"].reset_index(drop=True); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D: D.stack().reindex(mi).to_numpy(); p = lambda x: x.groupby(Z.g).rank(pct=True) - .5; Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
        for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k]) - 1), index=Z.index)).fillna(0)
        Z["V2"] = 0.0; Z["yb"] = pr(A["notte_barre"].shift(-1))
        for a in range(2018, 2025): r = Z.g.dt.year == a; Z.loc[r, "V2"] = sum(m.predict(Z.loc[r, T.F].to_numpy("float32")) for m in joblib.load(DATI / "p176" / f"v2_{a}.joblib")) / 5
        L.append(Z[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "V2", "ch", "P1"]]); print(gr, len(Z), round(len(Z) / Z.g.nunique()), flush=True)
    Z = pd.concat(L, ignore_index=True); Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0; Z.to_parquet(DATI / "p176d" / "tavola.parquet"); R, X = {}, {}; vecchia = pd.read_csv(RIS / "serie_v2_sviluppo.csv", index_col=0, parse_dates=True)["V2 tutti 25, corti possibili"]; X["elenco di prima"] = vecchia; f = Q.posizioni(Z, Z.V2, 25); X["elenco completo"] = Q.rend(f, 25); X["elenco completo, +1 pb per lato"] = Q.rend(f, 25, extra=1e-4); f.to_parquet(DATI / "p176d" / "posizioni.parquet")
    w = (f.y - f.yb).abs() > .05; f["yp"] = f.y.where(~w, f.lato * np.minimum(f.lato * f.y, f.lato * f.yb)); f["yt"] = f.y.where(~w, f.yb); X["asta lontana dalla barra oltre 5%: si usa la barra"] = Q.rend(f, 25, y="yt"); X["asta lontana dalla barra oltre 5%: si usa il prezzo peggiore per noi"] = Q.rend(f, 25, y="yp"); print("posizioni con asta lontana dalla barra", int(w.sum()), f[w].assign(asta=100 * f.lato * f.y, barra=100 * f.lato * f.yb).groupby("lato")[["asta", "barra"]].mean().round(1).to_dict())
    for k, s in X.items(): R[k] = {**Q.riga(s), **{str(a): round(100 * z, 1) for a, z in s.groupby(s.index.year).sum().items()}}
    h = f[f.sim.str.contains("~")]; h = h.assign(r=h.lato * h.y.fillna(0)); print("posizioni su societa' nuove", round(100 * len(h) / len(f), 1), "%; pb per lato", (1e4 * h.groupby("lato").r.mean()).round(1).to_dict(), "; senza prezzo il giorno dopo", int(h.y.isna().sum())); print(h.reindex(h.r.abs().sort_values(ascending=False).index)[["g", "sim", "lato", "y"]].head(16).to_string())
    R = pd.DataFrame(R).T; R.to_csv(RIS / "completo_sviluppo.csv"); pd.DataFrame(X).to_csv(RIS / "serie_completo_sviluppo.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())
