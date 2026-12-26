"""Prova 196: il modello (REGOLE.md). Stessa libreria e stessi parametri del modello della 176 (prova_176/insieme.py), 5 semi, nessuna taratura.
Uso: python3 -m stock.ricerca.prova_196.modello"""
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from stock.ricerca.prova_196 import dati as P

D = P.D; ANNI = range(2020, 2025); INSIEMI = {"tutto": P.TUTTE, "prezzi": P.PREZZI}


def posti(u, colonne):
    """Posto fra i titoli dello stesso giorno, da -0,5 a +0,5; il vuoto resta vuoto."""
    g = u.groupby("g", sort=False)
    return pd.DataFrame({k: (g[k].rank(pct=True) - .5).astype("float32") for k in colonne}, index=u.index)


def decisioni(cal):
    """Ultima seduta di ogni mese da dicembre 2019 a novembre 2024 (60 decisioni), e quella di dicembre 2024 (non serve)."""
    f = pd.Series(cal, index=cal).groupby(cal.to_period("M")).max()
    f = f[(f >= "2019-12-01") & (f < "2024-12-01")]
    return pd.DatetimeIndex(f.values)


def modelli_di(X, t):
    return [HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t) for s in range(1, 6)]


def punteggio(L, X):
    return sum(m.predict(X) for m in L) / len(L)


def main():
    u = pd.read_parquet(D / "tavola.parquet", columns=["g", "sim", "grandi", "y", "fine_y"] + P.TUTTE)
    cal = P.spy().index
    X = posti(u, P.TUTTE)
    bers = (u.groupby("g").y.rank(pct=True) - .5).astype("float32")
    giorni = np.sort(u.g.unique())
    esempio = u.g.isin(giorni[::5]) & u.y.notna()
    dec = decisioni(cal)
    assert len(dec) == 60
    fuori = []
    for a in ANNI:
        prima = cal[cal.year == a - 1].max()
        tr = esempio & (u.fine_y < prima)
        te_g = dec[(dec >= prima) & (dec < cal[cal.year == a].max() - pd.Timedelta(days=20))]
        assert len(te_g) == 12, (a, len(te_g))
        te = u.g.isin(te_g)
        r = u.loc[te, ["g", "sim", "grandi"]].copy()
        for nome, col in INSIEMI.items():
            f = D / f"modelli_{nome}_{a}.joblib"
            L = modelli_di(X.loc[tr, col].to_numpy("float32"), bers[tr].to_numpy())
            joblib.dump(L, f, compress=3)
            r[nome] = punteggio(L, X.loc[te, col].to_numpy("float32"))
        r.to_parquet(D / f"punteggi_{a}.parquet")
        fuori.append(r)
        print(a, "esempi", int(tr.sum()), "ultimo bersaglio", u.fine_y[tr].max().date(), "decisioni", te_g.min().date(), te_g.max().date(), "righe", len(r), flush=True)
    pd.concat(fuori).to_parquet(D / "punteggi.parquet")


if __name__ == "__main__":
    main()
