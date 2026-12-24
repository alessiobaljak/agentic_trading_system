"""Prova 176, versione V2 (REGOLE.md): il modello riaddestrato sui 1.500 titoli insieme (posti calcolati dentro ogni gruppo) e applicato a tutti. Uso: python3 -m stock.ricerca.prova_176.insieme anni 2018,2019 | conto [sviluppo|chiuso]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
RIS, DATI = Path(__file__).with_name("risultati"), Q.DATI; COL = ["g", "sim", "y", "nspy", "giorni", "giu"] + T.F


def leggi(et):
    a, b = (pd.read_parquet(DATI / f"p{n}_{et}.parquet", columns=COL) for n in (175, 176)); return pd.concat([a.assign(gr=0), b.assign(gr=1)], ignore_index=True)


def anni(L):
    from sklearn.ensemble import HistGradientBoostingRegressor
    B = leggi("sviluppo"); C = leggi("chiuso") if max(L) > 2024 else None
    if C is not None: B = pd.concat([B, C[C.g > B.g.max()]], ignore_index=True)
    y = B.g.dt.year
    for a in L:
        gt = np.sort(B.g[y < a].unique()); r = (y < a) & (B.g <= gt[-6]) & B.y.notna(); t = (B.y[r] - B.nspy[r]).clip(-.05, .05).to_numpy("float32"); X = B.loc[r, T.F].to_numpy("float32"); te = B[y == a]; p = np.zeros(len(te))
        for s in range(1, 6): p += HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t).predict(te[T.F].to_numpy("float32")) / 5
        te[["g", "sim", "y", "nspy", "giorni", "giu", "gr"]].assign(V2=p).to_parquet(DATI / f"p176_v2_{a}.parquet"); print(a, len(X), flush=True)


def conto(et="sviluppo"):
    Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p176_v2_20*.parquet")))], ignore_index=True); Z = Z[(Z.g.dt.year <= 2024) == (et == "sviluppo")]; R, S = {}, {}; pd.set_option("display.width", 240, "display.max_columns", 30)
    for n, z in {"V2 grandi 25": Z[Z.gr == 0], "V2 medie 25": Z[Z.gr == 1]}.items(): x = Q.rend(Q.posizioni(z, z.V2, 25), 25); S[n] = x
    i = S["V2 grandi 25"].index.intersection(S["V2 medie 25"].index); S["V2 meta' e meta'"] = (S["V2 grandi 25"][i] + S["V2 medie 25"][i]) / 2
    for n in (25, 50): S[f"V2 tutti {n}"] = Q.rend(Q.posizioni(Z, Z.V2, n), n)
    for n, x in S.items(): R[n] = {**Q.riga(x), **{str(a): round(100 * v, 1) for a, v in x.groupby(x.index.year).sum().items()}}
    R = pd.DataFrame(R).T; R.to_csv(RIS / f"v2_{et}.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())


if __name__ == "__main__": anni([int(x) for x in sys.argv[2].split(",")]) if sys.argv[1] == "anni" else conto(*sys.argv[2:])
