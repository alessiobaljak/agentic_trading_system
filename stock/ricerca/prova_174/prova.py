"""Prova 174 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_174.prova <anno> ; poi python3 -m stock.ricerca.prova_174.prova conto"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_170.prova import F0, DATI
from stock.ricerca.prova_172 import prova as Q
RIS = Path(__file__).with_name("risultati")


def anno(a):
    from sklearn.ensemble import HistGradientBoostingRegressor; from sklearn.linear_model import Ridge
    Z = pd.read_parquet(DATI / "p170_sviluppo.parquet"); y = Z.g.dt.year; gt = np.sort(Z.g[y < a].unique()); tr = Z[(y < a) & (Z.g <= gt[-6]) & Z.y.notna()]; te = Z[y == a]; t = (tr.y - tr.nspy).clip(-.05, .05)
    ri = Ridge(alpha=1000).fit(tr[F0], t); hg = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, random_state=174).fit(tr[F0], t)
    pd.DataFrame({"g": te.g, "sim": te.sim, "L": ri.predict(te[F0]), "T": hg.predict(te[F0])}).to_parquet(DATI / f"p174_{a}.parquet"); print(a, hg.n_iter_)


def conto():
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / "p172_sviluppo.parquet"); O = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p174_20*.parquet")))]); Z = Z.merge(O, on=["g", "sim"], how="inner")
    p = lambda c: Z.groupby("g")[c].rank(pct=True) - .5; Z["M"] = (p("L") + p("T")) / 2; Z["M"] = p("M"); A = Z.r2 + Z.r3; R, S = {}, {}
    for k, s in {"A": A, "T": Z["T"], "L": Z["L"], "M": Z.M, "A+M": A + 2 * Z.M}.items(): x = Q.rend(Q.posizioni(Z, s, 25), 25); R[k] = Q.riga(x); S[k] = x; print(k, (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
    R = pd.DataFrame(R).T; R.to_csv(RIS / "varianti_sviluppo.csv"); pd.DataFrame(S).to_csv(RIS / "serie_sviluppo.csv"); print(R.round(2).to_string())


if __name__ == "__main__": conto() if sys.argv[1] == "conto" else anno(int(sys.argv[1]))
