"""Prova 177 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_177.prova dati [et] | anno <Y> [et] | conto [et]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import PeriodoChiuso, aperta
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175.prova import F as F175
RIS = Path(__file__).with_name("risultati"); DATI = Q.DATI; F = F175 + ["salto_r", "salto", "salto_m", "dow1"]


def dati(et="sviluppo"):
    if et != "sviluppo" and not aperta(177): raise PeriodoChiuso("177 non aperta")
    P, spy, elig, scambi, A, _ = Q.dati(et); ap, ch, k = A["ap"], A["ch"], A["k"]; R = []
    for f in sorted(glob.glob(str(DATI / "p168" / "*.parquet"))):
        g = pd.Timestamp(Path(f).stem)
        if (g > pd.Timestamp("2024-12-31")) and et == "sviluppo": continue
        d = pd.read_parquet(f, columns=["sim", "min", "vw", "v"]); d = d[d["min"] <= 567]; d["pv"] = d.vw.astype(float) * d.v; x = d.groupby("sim")[["pv", "v"]].sum(); R.append((x.pv / x.v).rename(g))
    P0 = pd.DataFrame(R).reindex(index=ap.index, columns=ap.columns); s = P0 * k / ch.shift(1) - 1; s = s.where(s.abs() < .5); gi = ch / ap - 1; gb = P["Close"] / P["Open"].where(P["Open"] > 0) - 1; gi = gi.where((gi - gb).abs() < .05, gb); sg = spy["Close"] / spy["Open"] - 1
    Z = pd.read_parquet(DATI / f"p175_{et}.parquet", columns=["g", "sim"] + F175); 
    if et != "sviluppo": Z = Z[Z.g >= "2024-12-31"]
    cal = ap.index; dopo = pd.Series(cal, index=cal).shift(-1); Z["g1"] = Z.g.map(dopo); Z = Z[Z.g1.notna()]; ix = pd.MultiIndex.from_arrays([Z.g1, Z.sim]); pr = lambda D: D.stack().reindex(ix).to_numpy()
    Z["salto"], Z["y"] = pr(s), pr(gi); Z["spy_g"] = Z.g1.map(sg); Z = Z[Z.y.notna()]; Z["salto_r"] = Z.groupby("g1").salto.rank(pct=True) - .5; Z["salto_m"] = Z.groupby("g1").salto.transform("median"); Z["dow1"] = Z.g1.dt.dayofweek; Z.to_parquet(DATI / f"p177_{et}.parquet"); print(Z.shape, "con P0", round(Z.salto.notna().mean(), 2), Z.g1.min().date(), Z.g1.max().date())


def anno(a, et="sviluppo"):
    from sklearn.ensemble import HistGradientBoostingRegressor
    Z = pd.read_parquet(DATI / "p177_sviluppo.parquet")
    if et != "sviluppo": C = pd.read_parquet(DATI / f"p177_{et}.parquet"); Z = pd.concat([Z, C[C.g1 > Z.g1.max()]], ignore_index=True)
    y = Z.g1.dt.year; gt = np.sort(Z.g1[y < a].unique()); tr = Z[(y < a) & (Z.g1 <= gt[-6])]; te = Z[y == a]; t = (tr.y - tr.spy_g).clip(-.08, .08); p = np.zeros(len(te))
    for s in range(1, 6): p += HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(tr[F], t).predict(te[F]) / 5
    te[["g1", "sim", "y", "spy_g", "salto"]].assign(T=p).to_parquet(DATI / f"p177_{et}_{a}.parquet"); print(a, len(tr), flush=True)


def rend(Z, n=25, extra=0.0, solo=False):
    z = Z[Z.salto.notna()] if solo else Z; z = z[z.groupby("g1")["T"].transform("size") >= 2 * n + 20]; k = z.groupby("g1")["T"].rank(ascending=False, method="first"); c = z["T"].where(~(z.salto < Q.SSR)).groupby(z.g1).rank(method="first"); l = np.where(k <= n, 1, np.where(c <= n, -1, 0)); f = z.assign(lato=l)[l != 0]
    r = f.lato * f.y - Q.SEC - 2 * extra; L, C = (r[f.lato == s].groupby(f.g1).sum() / n for s in (1, -1)); return .5 * (L + C)


def conto(et="sviluppo"):
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / f"p177_{et}_20*.parquet")))]); R, S = {}, {}
    for n, kw in {"V0 tutti": {}, "solo con P0": dict(solo=True), "V0 +1pb": dict(extra=1e-4), "V0 +2pb": dict(extra=2e-4)}.items(): x = rend(Z, **kw); R[n] = Q.riga(x); S[n] = x
    N = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_175" / "risultati" / f"serie_{et}.csv", index_col=0, parse_dates=True)["T5|25"]; cal = N.index; g = S["V0 tutti"]; u = (N.shift(1).reindex(cal.union(g.index)).fillna(0) + g.reindex(cal.union(g.index)).fillna(0)); S["notte T5"] = N; S["unione"] = u; R["notte T5"] = Q.riga(N); R["unione notte e giorno"] = Q.riga(u)
    for k in ("V0 tutti", "unione"): print(k, (100 * S[k].groupby(S[k].index.year).sum()).round(1).to_dict())
    print("legame notte-giorno", round(N.shift(1).corr(g), 2)); R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "anno": anno(int(a[1]), *(a[2:]))
    else: {"dati": dati, "conto": conto}[a[0]](*a[1:])
