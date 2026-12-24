"""Prova 166: modello dentro la giornata su 22 fondi (REGOLE.md, AMBIGUITA.md).
Uso: python3 -m stock.ricerca.prova_166.prova dati | modello B30 | modello BF | conto"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_166.scarica import FONDI, CART
from stock.ricerca.vault import FINE_SVILUPPO, aperta, PeriodoChiuso
QUI = Path(__file__).parent; RIS = QUI / "risultati"
IDEC = np.arange(6, 78, 6)               # 10:00 ... 15:30


def griglia():
    A = {}
    for s in FONDI:
        d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(CART / f"{s}_*.parquet")))]).drop_duplicates(["g", "min"]); d["i"] = (d["min"] - 570) // 5
        A[s] = {k: d.pivot(index="g", columns="i", values=k).reindex(columns=range(78)) for k in ("o", "h", "l", "c", "vw", "v")}
    piene = A["SPY"]["v"]; g = piene.index[(piene.iloc[:, 45:].notna().sum(axis=1) >= 30)]
    if g.max() > FINE_SVILUPPO and not aperta(166): raise PeriodoChiuso("166 non aperta")
    X = {}
    for k in ("o", "h", "l", "c", "vw", "v"):
        X[k] = np.stack([A[s][k].reindex(g).to_numpy(float) for s in FONDI], 2)          # giorni, barre, fondi
    c = X["c"]; nd, nb, nf = c.shape
    f = pd.DataFrame(c.reshape(nd * nb, nf)).ffill(limit=78).to_numpy().reshape(nd, nb, nf)
    for k in ("o", "h", "l", "vw"): X[k] = np.where(np.isnan(X[k]), f, X[k])
    X["c"] = f; X["v"] = np.nan_to_num(X["v"]); return g, X


def ema(x, n):                             # lungo le barre continue
    return pd.DataFrame(x).ewm(span=n, adjust=False).mean().to_numpy()


def ingressi():
    g, X = griglia(); o, h, l, c, vw, v = (X[k] for k in ("o", "h", "l", "c", "vw", "v")); nd, nb, nf = c.shape
    piatto = c.reshape(nd * nb, nf); lc = np.log(piatto); r5 = np.vstack([np.zeros((1, nf)), np.diff(lc, axis=0)])
    d5 = pd.DataFrame(r5); su, giu = d5.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(), (-d5.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean(); rsi = (su / (su + giu) - .5).to_numpy()
    macd = ema(lc, 12) - ema(lc, 26); macd = macd - ema(macd, 9); m20 = pd.DataFrame(lc).rolling(20); bol = ((lc - m20.mean()) / m20.std().clip(lower=1e-6)).to_numpy()
    ap = np.log(o[:, 0, :]); ch = np.log(c[:, -1, :]); F, Y30, YF, meta = [], [], [], []
    r30 = np.stack([np.log(vw[:, min(i + 6, 77), :] / vw[:, i, :]) for i in IDEC], 1)          # rendimento da eseguire
    sig = pd.DataFrame(np.sqrt((r30 ** 2).mean(axis=1))).rolling(21).mean().shift(1).to_numpy()   # oscillazione media dei 30 minuti, sedute prima
    cumv = np.cumsum(v, 1); cumpv = np.cumsum(v * vw, 1); hi = np.maximum.accumulate(h, 1); lo = np.minimum.accumulate(l, 1); rv = np.sqrt(np.cumsum((r5.reshape(nd, nb, nf)) ** 2, 1))
    gg = pd.DatetimeIndex(g); mese = gg.to_period("M"); num = pd.Series(range(nd)).groupby(mese).cumcount().to_numpy(); tot = pd.Series(1, index=range(nd)).groupby(mese).transform("size").to_numpy()
    fm = np.where((num < 3), 1, np.where(gg.day >= 27, -1, 0))                                       # fine mese stimata dal calendario, non dal futuro
    notte = np.vstack([np.zeros((1, nf)), ap[1:] - ch[:-1]]); ieri = np.vstack([np.zeros((1, nf)), ch[:-1] - ap[:-1]])
    P = lc.reshape(nd, nb, nf); L = lambda a, i: a.reshape(nd, nb, nf)[:, i - 1, :]
    for j, i in enumerate(IDEC):
        u = P[:, i - 1, :]; z = sig
        def rit(n):                       # rendimento delle ultime n barre, anche a cavallo della notte
            k = np.arange(nd) * nb + i - 1 - n; return (u - np.where((k >= 0)[:, None], lc[np.maximum(k, 0)], u))
        base = {f"r{5*n}": rit(n) / z for n in (1, 3, 6)}
        base["r60"] = (u - (P[:, i - 13, :] if i >= 13 else ap)) / z; base["r120"] = (u - (P[:, i - 25, :] if i >= 25 else ap)) / z
        base["gg"] = (u - ap) / z; base["notte"] = notte / z; base["ieri"] = ieri / z
        base["vwap"] = (u - np.log(cumpv[:, i - 1, :] / np.maximum(cumv[:, i - 1, :], 1))) / z
        base["posto"] = (c[:, i - 1, :] - lo[:, i - 1, :]) / np.maximum(hi[:, i - 1, :] - lo[:, i - 1, :], 1e-9) - .5
        base["rsi"] = L(rsi, i); base["macd"] = L(macd, i) / z; base["bol"] = np.clip(L(bol, i), -4, 4)
        v30 = v[:, i - 6:i, :].sum(1); base["vol"] = np.log1p(v30) - np.log1p(pd.DataFrame(v30).rolling(21).mean().shift(1).to_numpy())
        base["osc"] = np.log(np.maximum(rv[:, i - 1, :], 1e-6)) - np.log(np.maximum(pd.DataFrame(rv[:, i - 1, :]).rolling(21).mean().shift(1).to_numpy(), 1e-6))
        base["stessa_ora"] = np.vstack([np.zeros((1, nf)), r30[:-1, j, :]]) / z
        for s in ("SPY", "TLT", "HYG", "GLD", "SMH"):
            k = FONDI.index(s)
            base[f"{s}_r30"] = np.repeat(base["r30"][:, [k]], nf, 1); base[f"{s}_gg"] = np.repeat(base["gg"][:, [k]], nf, 1)
        base["dSPY_r30"] = base["r30"] - base["SPY_r30"]; base["dSPY_gg"] = base["gg"] - base["SPY_gg"]
        base["ora"] = np.full((nd, nf), j); base["dow"] = np.repeat(gg.dayofweek.to_numpy()[:, None], nf, 1); base["fm"] = np.repeat(fm[:, None], nf, 1); base["fondo"] = np.repeat(np.arange(nf)[None], nd, 0)
        nomi = list(base); F.append(np.stack([base[k] for k in nomi], 2).astype("float32"))
        yf = np.log(vw[:, 77, :] / vw[:, i, :]); Y30.append(r30[:, j, :]); YF.append(yf)
    F = np.stack(F, 1); Y30 = np.stack(Y30, 1); YF = np.stack(YF, 1)                                  # giorni, ore, fondi, colonne
    np.savez(CART / "ingressi.npz", F=np.clip(np.nan_to_num(F, nan=0, posinf=0, neginf=0), -20, 20), Y30=Y30, YF=YF, sig=sig, px=vw[:, IDEC, :], g=gg.values.astype("datetime64[D]").astype("int64"), nomi=np.array(nomi)); print(F.shape, nomi)


def modello(b):
    from sklearn.ensemble import HistGradientBoostingRegressor; from sklearn.linear_model import Ridge
    Z = np.load(CART / "ingressi.npz"); F = Z["F"]; Y = Z["Y30" if b == "B30" else "YF"]; sig = Z["sig"]; g = pd.DatetimeIndex(Z["g"].astype("datetime64[D]")); anni = g.year
    y = np.clip(np.nan_to_num(Y / sig[:, None, :], nan=0, posinf=0, neginf=0), -8, 8); ok = np.isfinite(sig).all(1); nf = F.shape[2]; R = {k: np.full(Y.shape, np.nan, "float32") for k in "LAM"}; S = {}
    for a in range(2018, anni.max() + 1):
        tr = np.flatnonzero((anni < a) & ok)[:-5]; te = np.flatnonzero((anni == a) & ok); Xt = F[tr].reshape(-1, F.shape[3]); yt = y[tr].reshape(-1); Xe = F[te].reshape(-1, F.shape[3])
        m, s = Xt.mean(0), Xt.std(0) + 1e-9; D = lambda X: np.hstack([(X - m) / s, np.eye(nf, dtype="float32")[X[:, -1].astype(int)]])
        ri = Ridge(alpha=1000).fit(D(Xt), yt); hg = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, random_state=166).fit(Xt, yt)
        pt, pe = {"L": ri.predict(D(Xt)), "A": hg.predict(Xt)}, {"L": ri.predict(D(Xe)), "A": hg.predict(Xe)}
        q = {k: pt[k].std() for k in pt}; pt["M"] = sum(pt[k] / q[k] for k in "LA") / 2; pe["M"] = sum(pe[k] / q[k] for k in "LA") / 2
        for k in "LAM": R[k][te] = pe[k].reshape(len(te), *Y.shape[1:]); S[(a, k)] = np.quantile(np.abs(pt[k]), .8)
        ye = y[te].reshape(-1); print(b, a, {k: round(float(np.corrcoef(pe[k], ye)[0, 1]), 4) for k in "LAM"}, flush=True)
    np.savez(CART / f"prev_{b}.npz", **R, chiavi=np.array([f"{a}|{k}|{v}" for (a, k), v in S.items()]))


def conto(b, k, q, molt=1.0, somma=2.0):
    """Rendimento netto del giorno, senza interessi."""
    Z = np.load(CART / "ingressi.npz"); Pz = np.load(CART / f"prev_{b}.npz"); g = pd.DatetimeIndex(Z["g"].astype("datetime64[D]")); Y = np.expm1(np.nan_to_num(Z["Y30" if b == "B30" else "YF"])); sig = Z["sig"]; p = Pz[k]
    so = {(int(x.split("|")[0]), x.split("|")[1]): float(x.split("|")[2]) for x in Pz["chiavi"]}; s = np.array([so.get((a, k), np.inf) if q else 0.0 for a in g.year])[:, None, None]
    act = np.isfinite(p) & (np.abs(p) > s); inv = np.where(act, 1 / sig[:, None, :], 0); w = inv / np.maximum(inv.sum(2, keepdims=True), 1e-12) * somma; w = np.minimum(w, somma / 4) * np.sign(np.nan_to_num(p))
    if b == "BF": w = w / 12
    sp = molt * (0.005 / Z["px"] + 0.00002); lordo = (w * Y).sum((1, 2)); costo = (np.abs(w) * 2 * sp).sum((1, 2)); v = g.year >= 2018
    return pd.DataFrame({"lordo": lordo, "netto": lordo - costo, "giro": np.abs(w).sum((1, 2))}, index=g)[v]


def riga(d):
    x = d.netto; t = lambda z: z.mean() / z.std() * np.sqrt(len(z)); a = x.groupby(x.index.year).sum(); f = lambda p: 100 * (x.groupby(x.index.to_period(p)).sum() > 0).mean()
    return dict(lordo_pb=1e4 * d.lordo.mean(), t_lordo=t(d.lordo), netto_pb=1e4 * x.mean(), t=t(x), sharpe=x.mean() / x.std() * 252 ** .5, annuo=100 * x.mean() * 252, giorni=100 * (x > 0).mean(), sett=f("W"), mesi=f("M"), peggiore=100 * x.min(), anni_neg=int((a < 0).sum()), giro=d.giro.mean(), lordo_per_lato_pb=1e4 * d.lordo.sum() / (2 * d.giro.sum()))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "dati": ingressi()
    elif c == "modello": modello(sys.argv[2])
    else:
        pd.set_option("display.width", 220, "display.max_columns", 20); T, S = {}, {}
        for m in (1.0, 2.0):
            for b in ("B30", "BF"):
                for k in "LAM":
                    for q in (0, .8): d = conto(b, k, q, m); T[(m, f"{b}|{k}|q{q}")] = riga(d); S[f"{b}|{k}|q{q}|x{m:g}"] = d.netto
        T = pd.DataFrame(T).T; et = "sviluppo" if len(sys.argv) < 3 else sys.argv[2]; T.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(T.round(2).to_string())
