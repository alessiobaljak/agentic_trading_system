"""Prova 244, punto 3: 100 giri con titoli a caso (stesse date, stessa fascia di prezzo e di scambi, senza avviso), semi 0-99, su V1."""
import re
import numpy as np, pandas as pd
from stock.ricerca.prova_244.casi import D, DATI, QUI, indici, legame_pulito
from stock.ricerca.prova_244.universo import FUORI_SIC, NOMI
from stock.ricerca.prova_244 import conto as K, prova as P

PREZZI, SCAMBI = [5, 10, 20, 50, 100, 200, np.inf], [1e6, 3e6, 1e7, 3e7, 1e8, np.inf]


def main():
    cal, sedute, U, _, _ = P.dati(); F = K.fondi_quotati()[1]; spy = pd.Series(F["SPY"][0][1:] / F["SPY"][0][:-1] - 1, index=sedute)
    Z = pd.read_parquet(D / "largo.parquet").drop_duplicates(["serie", "g"]); Z["serie"] = Z.serie.astype(str)
    M = {k: Z.pivot(index="g", columns="serie", values=k).reindex(sedute) for k in ("o_r", "c_r", "o_a", "c_a", "v")}; del Z
    S = M["c_r"].columns; col = {s: i for i, s in enumerate(S)}
    med = (M["c_r"] * M["v"]).fillna(0).astype("float64").rolling(20).median().to_numpy(); C = M["c_r"].to_numpy(); O = M["o_a"].to_numpy()
    L = legame_pulito(); L = L[L.serie.isin(col)]
    so = pd.read_parquet(DATI / "depositi_sec" / "societa.parquet")
    fuori = set(so.cik[so.settore.isin([str(x) for x in FUORI_SIC]) | so.nome.str.upper().str.contains(NOMI)])
    L = L[~L.cik.isin(fuori)]
    nt = indici(); nt = {c: np.sort(g.depositato.to_numpy()) for c, g in nt.groupby("cik")}

    def senza(c, g):
        x = nt.get(c)
        return x is None or not ((x <= g) & (x > g - np.timedelta64(365, "D"))).any()
    serie_nt = set(U.serie); pool = []
    for r in U.itertuples():
        e, g = r.e, sedute[r.e]
        y = L[(L.da <= g) & (L.a >= g)].drop_duplicates("serie")
        j = np.array([col[s] for s in y.serie]); pr, sc = C[e - 1, j], med[e - 1, j]
        a, b = np.searchsorted(PREZZI, r.prezzo, "right"), np.searchsorted(SCAMBI, r.scambi, "right")
        ok = (np.searchsorted(PREZZI, np.nan_to_num(pr), "right") == a) & (np.searchsorted(SCAMBI, np.nan_to_num(sc), "right") == b) & (O[e, j] > 0)
        pool.append([S[k] for k, c in zip(j[ok], y.cik.to_numpy()[ok]) if senza(c, g.to_datetime64())])
    n = np.array([len(x) for x in pool]); print("titoli disponibili per caso: min", n.min(), "mediana", int(np.median(n)), "casi senza", int((n == 0).sum()))
    cache = {}

    def pos(s, e):
        if (s, e) not in cache:
            d = pd.DataFrame({k: M[k][s] for k in M}).rename_axis("g").reset_index().dropna(subset=["v"])
            cache[(s, e)] = K.posizione(K.serie(d, sedute, e, s), e, 60, len(sedute))
        return cache[(s, e)]
    righe = []
    for seme in range(100):
        rng = np.random.default_rng(seme); PP = []
        for r, x in zip(U.itertuples(), pool):
            if not x: continue
            s = x[rng.integers(len(x))]; p = pos(s, r.e)
            if p: PP.append({**p, "caso": r.caso, "serie": s})
        m = P.misure(K.simula(PP, cal, F, True), spy); righe.append(dict(seme=seme, casi=len(PP), **m, punto1=P.punto1(m)))
        if seme % 20 == 0: print("giro", seme, flush=True)
    R = pd.DataFrame(righe); R.to_csv(QUI / "risultati" / "giri_a_caso.csv", index=False)
    print("punto1 passa in", int(R.punto1.sum()), "giri su 100; totale a caso mediano", round(R.totale.median(), 3), "5%-95%", [round(R.totale.quantile(q), 3) for q in (.05, .95)], "discesa mediana", round(R.discesa.median(), 3))


if __name__ == "__main__":
    main()
