"""Prova 164: presa di profitto e stop in giornata su SPY e QQQ (REGOLE.md). Uso: python3 -m stock.ricerca.prova_164.prova"""
import glob, itertools
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
from stock.ricerca.vault import taglia, controlla_serie

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
E0, E1 = 601, 955                       # entrata all'apertura del minuto 10:01 (dopo la barra delle 10:00), uscita 15:55
PRESE, STOP = (0.1, 0.2, 0.3, 0.5, 1.0, 99.0), (0.2, 0.5, 1.0, 2.0, 99.0)


def minuti(s):
    f = [x for a in range(2016, 2025) for m, n in (("01", "04"), ("04", "07"), ("07", "10"), ("10", "01"))
         for x in glob.glob(str(DATI / f"alpaca_{s}_1Min_{a}-{m}-01_{a + (n == '01' and m == '10')}-{n}-01_all.csv.gz"))]
    d = pd.concat([pd.read_csv(x) for x in f]); c0 = d.columns[0]
    t = pd.to_datetime(d[c0], utc=True).dt.tz_convert("America/New_York"); d["g"] = t.dt.tz_localize(None).dt.normalize(); d["min"] = t.dt.hour * 60 + t.dt.minute
    d = d[(d["min"] >= 570) & (d["min"] < 960)].drop_duplicates(["g", "min"])
    return {k: taglia(d.pivot(index="g", columns="min", values=k).reindex(columns=range(570, 960))) for k in ("Open", "High", "Low", "Close")}


@njit(cache=True)
def gioca(O, H, L, C, segno, presa, stop, spesa):
    n = O.shape[0]; out = np.full(n, np.nan)
    for d in range(n):
        s = segno[d]
        if s == 0 or np.isnan(s) or np.isnan(O[d, 0]): continue
        e = O[d, 0]; liv_p = e * (1 + s * presa / 100); liv_s = e * (1 - s * stop / 100); u = np.nan; ult = e
        for m in range(O.shape[1]):
            if np.isnan(O[d, m]): continue
            basso, alto, o = L[d, m], H[d, m], O[d, m]
            if s > 0:
                if basso <= liv_s: u = min(o, liv_s); break
                if alto >= liv_p: u = liv_p; break
            else:
                if alto >= liv_s: u = max(o, liv_s); break
                if basso <= liv_p: u = liv_p; break
            ult = C[d, m]
        if np.isnan(u): u = ult
        out[d] = s * (u / e - 1) - 2 * spesa
    return out


def segnali(P):
    c = P["Close"].ffill(axis=1).iloc[:, -1]; o = P["Open"].bfill(axis=1).iloc[:, 0]; m10 = P["Close"].loc[:, :599].ffill(axis=1).iloc[:, -1]; ci = c.shift(1)
    d = c.diff(); su, giu = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean(); rsi = (100 - 100 / (1 + su / giu)).shift(1)
    m200 = c.rolling(200).mean().shift(1)
    return {"rialzo": c * 0 + 1, "ribasso": c * 0 - 1, "verso30": np.sign(m10 - o), "contro30": -np.sign(m10 - o), "controsalto": -np.sign(o - ci), "salto": np.sign(o - ci),
            "sopra200": (ci > m200).astype(float), "rsi2": (rsi < 10).astype(float)}


def misura(x):
    x = x.dropna(); t = x.mean() / x.std() * np.sqrt(len(x)); a = x.groupby(x.index.year).sum()
    return dict(n=len(x), media_pb=1e4 * x.mean(), t=t, buoni=100 * (x > 0).mean(), peggiore=100 * x.min(), annuo=100 * x.sum() / (len(x.index.year.unique())), anni_neg=int((a < 0).sum()), mesi_buoni=100 * (x.groupby(x.index.to_period("M")).sum() > 0).mean())


def main():
    pd.set_option("display.width", 200, "display.max_columns", 20)
    for spesa in (0.00005, 0.0001):
        S = {}
        for f in ("SPY", "QQQ"):
            P = minuti(f); seg = segnali(P); q = [P[k].loc[:, E0:E1 - 1].to_numpy() for k in ("Open", "High", "Low", "Close")]
            for (n, s), p, st in itertools.product(seg.items(), PRESE, STOP):
                S[f"{f}|{n}|p{p}|s{st}"] = pd.Series(gioca(*q, s.to_numpy(float), p, st, spesa), index=P["Open"].index)
        D = pd.DataFrame(S); controlla_serie(D); T = pd.DataFrame({k: misura(D[k]) for k in D}).T; T.to_csv(RIS / f"tabella_{spesa}.csv")
        print(f"\n== spesa {spesa}: {len(T)} versioni, positive {(T.media_pb > 0).sum()}, mediana {T.media_pb.median():.2f} pb al giorno; giorni {len(D)} dal {D.index[0].date()}")
        print(T.sort_values("t", ascending=False).head(5).round(2)); print(T.sort_values("buoni", ascending=False).head(6).round(2))
        print(T.groupby([k.split("|")[2] for k in T.index])[["media_pb", "buoni"]].mean().round(2).T); print(T.groupby([k.split("|")[3] for k in T.index])[["media_pb", "buoni"]].mean().round(2).T); print(T.groupby([k.split("|")[1] for k in T.index])[["media_pb", "t", "buoni"]].mean().round(2).T)
        W = []
        for a in range(2018, 2025):
            tt = pd.DataFrame({k: misura(D[k][D.index.year < a]) for k in D}).T; ok = tt[(tt.media_pb > 0) & (tt.t >= 1)]
            if ok.empty: print(a, "nessuna"); continue
            v = ok.sort_values(["buoni", "t"], ascending=False).index[0]; x = D[v][D.index.year == a]; W.append(x); print(a, v, "prima", round(ok.loc[v, "buoni"], 1), "poi buoni", round(100 * (x.dropna() > 0).mean(), 1), "somma %", round(100 * x.sum(), 2))
        if W: w = pd.concat(W); print("SCELTA ANNO PER ANNO", {k: round(float(v), 2) for k, v in misura(w).items()}); w.to_csv(RIS / f"serie_scelta_{spesa}.csv")


if __name__ == "__main__":
    main()
