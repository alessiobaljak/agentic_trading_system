"""Prova 170: ordini limite d'asta scelti da un modello (REGOLE.md). Uso: python3 -m stock.ricerca.prova_170.prova dati|modello|conto [sviluppo]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
GRIGLIA = np.round(np.arange(-0.03, 0.0301, 0.001), 4); TAU = 0.0010; SEC, PRESTITO = 0.0000206, 0.03


def posto(x, ok):
    """Posto fra i titoli del giorno, da -0,5 a +0,5; mancante = 0."""
    r = x.where(ok).rank(axis=1); n = r.count(axis=1); return r.sub(1).div((n - 1).clip(lower=1), axis=0).sub(.5).fillna(0.0)


def pannello(P, spy, elig, P1, A):
    """Una riga per titolo eleggibile e giorno: dati d'ingresso noti alle 15:45, d, bersaglio."""
    no, gi, C, V = A["notte"], A["giorno"], P["Close"], P["Volume"]; ch, ap = A["ch"], A["ap"]
    d = ch / P1 - 1; d = d.where(d.abs() < .15); ok = elig.shift(1, fill_value=False) & P1.notna() & ap.notna()
    m = lambda x, n: x.rolling(n, min_periods=int(np.ceil(.9 * n))).mean(); r = C.pct_change(fill_method=None); X = {}
    for n in (5, 21, 63, 252): X[f"notte{n}"] = m(no, n); X[f"giorno{n}"] = m(gi.shift(1), n)
    X["ultima_notte"] = no; X["oggi"] = P1 / ap - 1; X["ieri"] = gi.shift(1); c1 = C.shift(1)
    X["r5"] = c1 / C.shift(6) - 1; X["r21"] = c1 / C.shift(22) - 1; X["r252"] = C.shift(22) / C.shift(253) - 1; osc = r.rolling(21, min_periods=15).std().shift(1); X["osc"] = osc
    dv = (C * V); X["scambi"] = dv.rolling(21, min_periods=15).mean().shift(1); X["vol"] = (V / V.rolling(21, min_periods=15).mean()).shift(1); X["max"] = c1 / C.rolling(252, min_periods=120).max().shift(1)
    sc = d.abs().rolling(21, min_periods=5).mean().shift(1); X["scarto"] = sc
    cal = C.index; gg = pd.Series(cal, index=cal).shift(-1).sub(pd.Series(cal, index=cal)).dt.days; nspy = (spy["Open"] / spy["Close"].shift(1) - 1).shift(-1)
    y = no.shift(-1); ok &= sc.notna(); T = {k: posto(v, ok).where(ok).stack() for k, v in X.items()}; idx = T["osc"].index; Z = pd.DataFrame({k: v.reindex(idx).astype("float32") for k, v in T.items()})
    for k, v in {"P1": P1, "ch": ch, "d": d, "y": y, "sc": sc, "osc_g": osc}.items(): Z[k] = v.where(ok).stack().reindex(idx)
    Z = Z.reset_index(); Z.columns = ["g", "sim"] + list(Z.columns[2:]); Z["dow"] = Z.g.dt.dayofweek; Z["lungo"] = (Z.g.map(gg) > 3).astype(int); Z["giorni"] = Z.g.map(gg); Z["nspy"] = Z.g.map(nspy); return Z, list(X) + ["dow", "lungo"]


def dati(et="sviluppo"):
    from stock.ricerca.prova_006 import prova as p6
    P, spy, u = p6.carica(); _, elig, _ = p6.prepara(P, u); A = aste.pannelli(P)
    p1 = pd.concat([pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"p1545": [""]}, parse_dates=["giorno"]) for f in sorted(glob.glob(str(DATI / "ore1545" / "p1545_*.csv.gz")))])
    P1 = p1[p1.barre >= 2].drop_duplicates(["giorno", "simbolo"]).pivot(index="giorno", columns="simbolo", values="p1545").reindex(index=elig.index, columns=elig.columns)
    Z, F = pannello(P, spy, elig, P1, A); Z.to_parquet(DATI / f"p170_{et}.parquet"); print(Z.shape, F, Z.g.min(), Z.g.max(), Z[["d", "y"]].notna().mean().to_dict())


F0 = ["notte5", "giorno5", "notte21", "giorno21", "notte63", "giorno63", "notte252", "giorno252", "ultima_notte", "oggi", "ieri", "r5", "r21", "r252", "osc", "scambi", "vol", "max", "scarto", "dow", "lungo"]


def lin(X, d, o): return np.column_stack([X, np.minimum(d, 0) * 100, np.maximum(d, 0) * 100, np.minimum(d, 0) * 100 * o, np.maximum(d, 0) * 100 * o])


def addestra(tr):
    from sklearn.ensemble import HistGradientBoostingRegressor; from sklearn.linear_model import Ridge
    X = tr[F0].to_numpy("float32"); d = tr.d.clip(-.03, .03).to_numpy(); y = (tr.y - tr.nspy).clip(-.05, .05).to_numpy(); o = tr.osc.to_numpy()
    ri = Ridge(alpha=1000).fit(lin(X, d, o), y); mono = [0] * len(F0) + [-1]
    hg = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, random_state=170, monotonic_cst=mono).fit(np.column_stack([X, d]), y); return ri, hg


def ordini(te, mod):
    """Limiti d'acquisto e di vendita e guadagno atteso, per L, A, M."""
    ri, hg = mod; X = te[F0].to_numpy("float32"); o = te.osc.to_numpy(); n = len(te); G = len(GRIGLIA); nL = np.empty((n, G), "float32"); nA = np.empty((n, G), "float32")
    for j, dd in enumerate(GRIGLIA): dv = np.full(n, dd); nL[:, j] = ri.predict(lin(X, dv, o)); nA[:, j] = hg.predict(np.column_stack([X, dv]))
    b = np.maximum(te.sc.to_numpy(), 2e-4)[:, None]; p = np.exp(-np.abs(GRIGLIA)[None] / b); p /= p.sum(1, keepdims=True); out = {}
    for k, N in (("L", nL), ("A", nA), ("M", (nL + nA) / 2)):
        N = np.minimum.accumulate(N, 1)                                                        # mai crescente in d
        B = N >= TAU; S = N <= -(TAU + PRESTITO / 360 * te.giorni.to_numpy()[:, None])
        out[f"b_{k}"] = np.where(B.any(1), GRIGLIA[np.maximum(B.sum(1) - 1, 0)], np.nan); out[f"s_{k}"] = np.where(S.any(1), GRIGLIA[np.argmax(S, 1)], np.nan)
        out[f"gb_{k}"] = (p * N * B).sum(1); out[f"gs_{k}"] = (-p * N * S).sum(1); out[f"n0_{k}"] = N[:, G // 2]
    return pd.DataFrame(out, index=te.index).astype("float32")


def modello(et="sviluppo"):
    Z = pd.read_parquet(DATI / f"p170_{et}.parquet"); a = Z.g.dt.year; R = []
    for y in range(2018, a.max() + 1):
        gt = np.sort(Z.g[a < y].unique()); tr = Z[(a < y) & (Z.g <= gt[-6]) & Z.d.notna() & Z.y.notna()]; te = Z[a == y]; mod = addestra(tr); o = ordini(te, mod); R.append(o)
        v = te.d.notna() & te.y.notna(); print(y, len(tr), "legame n(0)-notte", {k: round(float(np.corrcoef(o[f"n0_{k}"][v], (te.y - te.nspy).clip(-.05, .05)[v])[0, 1]), 4) for k in "LAM"}, flush=True)
    pd.concat(R).to_parquet(DATI / f"p170_ordini_{et}.parquet")


def gioca(Z, k, conto, taglia, nb, ns, coperta, extra=0.0):
    cal = np.sort(Z.g.unique()); L = []
    for lato, n in ((1, nb), (-1, ns)):
        if not n: continue
        gu, li = (f"gb_{k}", f"b_{k}") if lato > 0 else (f"gs_{k}", f"s_{k}"); z = Z[Z[li].notna() & (Z[gu] > 0)]; z = z[z.groupby("g")[gu].rank(ascending=False, method="first") <= n]
        lim = np.floor(z.P1 * (1 + z[li]) * 100 + 1e-6) / 100 if lato > 0 else np.ceil(z.P1 * (1 + z[li]) * 100 - 1e-6) / 100; q = np.floor(taglia / np.maximum(lim, z.P1))
        f = z[(q > 0) & z.ch.notna() & z.y.notna() & ((z.ch <= lim + 1e-9) if lato > 0 else (z.ch >= lim - 1e-9))].copy(); f["q"] = q[f.index]; f["lato"] = lato; L.append(f)
    f = pd.concat(L); f["r"] = f.lato * f.y - SEC - np.where(f.lato < 0, PRESTITO / 360 * f.giorni, 0) - 2 * extra; f["val"] = f.q * f.ch; f["usd"] = f.val * f.r; s = f.groupby("g").usd.sum(); e = (f.val * f.lato).groupby(f.g).sum()
    if coperta: h = f.groupby("g").nspy.first(); s = s - e * h - e.abs() * 2e-4
    return (s / conto).reindex(cal).fillna(0.0), f, (f.groupby("g").val.sum() / conto).reindex(cal).fillna(0.0)


VERS = {"C1": (1e4, 500, 40, 0, True), "C2": (1e4, 500, 40, 0, False), "C3": (1e5, 1000, 100, 100, False), "C4": (1e5, 1000, 200, 0, True)}


def conto(et="sviluppo"):
    from stock.ricerca.prova_168.prova import riga
    Z = pd.read_parquet(DATI / f"p170_{et}.parquet"); O = pd.read_parquet(DATI / f"p170_ordini_{et}.parquet"); Z = Z.loc[O.index].join(O); R, S = {}, {}
    for ex in (0.0, 2e-4, 5e-4):
        for v, par in VERS.items():
            for k in "LAM":
                if ex and k != "M": continue
                s, f, lo = gioca(Z, k, *par, extra=ex); n = f"{v}|{k}|{1e4*ex:g}pb"; S[n] = s; R[n] = {**riga(s, f), "investito": lo.mean()}
                if v in ("C1", "C3") and k == "M" and not ex: print(n, "per anno %", (100 * s.groupby(s.index.year).sum()).round(1).to_dict(), "per lato pb", (1e4 * f.groupby("lato").r.mean()).round(1).to_dict())
    R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); pd.set_option("display.width", 240, "display.max_columns", 20); print(R.round(2).to_string())


if __name__ == "__main__": {"dati": dati, "modello": modello, "conto": conto}[sys.argv[1]](*sys.argv[2:])
