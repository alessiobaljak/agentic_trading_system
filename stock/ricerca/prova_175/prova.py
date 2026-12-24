"""Prova 175 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_175.prova dati [et] | anno <Y> [et] | conto [et]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
RIS = Path(__file__).with_name("risultati"); DATI = Q.DATI
F = M0.F0 + ["giu_r", "q15", "q30", "prezzo"]


def dati(et="sviluppo"):
    """Dati d'ingresso della 170 e tabella della 172 sulle stesse righe."""
    P, spy, elig, scambi, A, P1 = Q.dati(et); P1 = P1.reindex(index=elig.index, columns=elig.columns); Z, _ = M0.pannello(P, spy, elig, P1, A); T = pd.read_parquet(DATI / f"p172_{et}.parquet", columns=["g", "sim", "r2", "r3", "giu", "q15", "q30"])
    Z = Z.merge(T, on=["g", "sim"], how="left"); p = lambda c: Z.groupby("g")[c].rank(pct=True) - .5; Z["giu"] = Z.giu.fillna(Z.P1 * 0); Z["giu_r"] = p("giu"); Z["prezzo"] = p("P1"); Z[["q15", "q30"]] = Z[["q15", "q30"]].fillna(0)
    for c in F: Z[c] = Z[c].astype("float32")
    Z.to_parquet(DATI / f"p175_{et}.parquet"); print(Z.shape, Z.g.min().date(), Z.g.max().date(), Z.r2.notna().mean())


def anno(a, et="sviluppo"):
    from sklearn.ensemble import HistGradientBoostingRegressor
    Z = pd.read_parquet(DATI / "p175_sviluppo.parquet")
    if et != "sviluppo": C = pd.read_parquet(DATI / f"p175_{et}.parquet"); Z = pd.concat([Z, C[C.g > Z.g.max()]], ignore_index=True)
    y = Z.g.dt.year; gt = np.sort(Z.g[y < a].unique()); tr = Z[(y < a) & (Z.g <= gt[-6]) & Z.y.notna()]; te = Z[y == a]; t = (tr.y - tr.nspy).clip(-.05, .05); p = np.zeros(len(te))
    for s in range(1, 6): p += HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(tr[F], t).predict(te[F]) / 5
    pd.DataFrame({"g": te.g, "sim": te.sim, "T5": p}).to_parquet(DATI / f"p175_{et}_{a}.parquet"); print(a, len(tr), flush=True)


def unisci(et="sviluppo"):
    Z = pd.read_parquet(DATI / f"p172_{et}.parquet"); O = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / f"p175_{et}_20*.parquet")))]); Z = Z.merge(O, on=["g", "sim"], how="inner"); Z["A"] = Z.r2 + Z.r3; Z["AT"] = Z.A + 2 * (Z.groupby("g").T5.rank(pct=True) - .5); return Z


def conto(et="sviluppo"):
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = unisci(et); R, S = {}, {}
    for k in ("AT", "T5", "A"):
        for n in (25, 50): x = Q.rend(Q.posizioni(Z, Z[k], n), n); R[f"{k}|{n}"] = Q.riga(x); S[f"{k}|{n}"] = x; print(k, n, (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
    f = Q.posizioni(Z, Z.AT, 25)
    for e in (1e-4, 2e-4): R[f"AT|25 +{1e4*e:g}pb per lato"] = Q.riga(Q.rend(f, 25, extra=e))
    R["AT|25 con le barre"] = Q.riga(Q.rend(f, 25, y="yb")); R["AT|25 solo lungo"] = Q.riga(Q.rend(f, 25, "L")); R["AT|25 L-SPY"] = Q.riga(Q.rend(f, 25, "L-SPY")); R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "anno": anno(int(a[1]), *(a[2:]))
    else: {"dati": dati, "conto": conto}[a[0]](*a[1:])
