"""Ricerca 13: modello lineare e ad alberi su soli prezzi e calendario, imparato sui cambi BCE dal 1999 e riallenato ogni anno; previsione a H giorni; Sharpe del prezzo per pezzo."""
import numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.base import TMP
H = int(sys.argv[1]) if len(sys.argv) > 1 else 5
GR = {"SC": "EURSEK EURNOK USDSEK USDNOK".split(), "CE": "EURPLN EURHUF EURCZK USDPLN USDHUF USDCZK".split(), "EM": "USDTRY USDZAR USDMXN".split(), "AS": "USDSGD EURSGD".split()}; COP = sum(GR.values(), [])
G = mo.lavorativi(); cas = mo.casella(G); z, v = mo.unita(COP, G); l = mo.cambi(G); g = z.index; zz = z.fillna(0); cs = zz.cumsum()
ex, _ = mo.unita(["EURUSD", "USDJPY", "AUDUSD", "GBPUSD", "USDCAD"], G); ex = ex.fillna(0); K = (1, 3, 5, 10, 20, 60, 120, 250)
cal = mo.profilo(z, cas, 22, range(2003, 2021), [.5, 1, 1, 1, .5], 300); mm = mo.profilo(z, G.month.to_numpy() - 1, 12, range(2003, 2021), [1.0], 600)
def tabella(p):
    X = {}
    for k in K: X[f"m{k}"] = zz[p].rolling(k).sum() / np.sqrt(k)
    lp = l[p[:3]] - l[p[3:]]
    for k in (60, 250, 750): X[f"d{k}"] = ((lp - lp.rolling(k).mean()) / lp.rolling(k).std()).clip(-3, 3)
    for e in ex:
        for k in (3, 20, 60): X[f"{e}{k}"] = ex[e].rolling(k).sum() / np.sqrt(k)
    gr = [q for q in next(x for x in GR.values() if p in x) if q[:3] == p[:3] and q != p]
    for k in (5, 20, 60): X[f"gr{k}"] = (zz[gr].mean(axis=1).rolling(k).sum() / np.sqrt(k)) if gr else 0.0
    vr = np.log(v[p] / v[p].rolling(250, min_periods=60).mean()); X["vol"] = vr; X["m20v"] = X["m20"] * vr
    j = COP.index(p); i = np.arange(len(g)); c = np.zeros(len(g)); m = np.zeros(len(g)); an = g.year.to_numpy(); ok = an >= 2003; mes = G.month.to_numpy() - 1
    for h in range(1, H + 1): c[ok] += [cal[a][cas[x + h], j] for a, x in zip(an[ok], i[ok])]; m[ok] += [mm[a][mes[x + h], j] for a, x in zip(an[ok], i[ok])]
    X["cal"] = c / H; X["mese"] = m / H
    return pd.DataFrame(X, index=g)
X = {p: tabella(p) for p in COP}; Y = {p: (cs[p].shift(-H) - cs[p]) / np.sqrt(H) for p in COP}; val = {p: z[p].rolling(300).count() >= 290 for p in COP}
pr = {m: pd.DataFrame(0.0, g, COP) for m in ("retta", "alberi", "retta_nocal")}
for nome, gr in GR.items():
    for a in range(2007, 2021):
        fine = pd.Timestamp(f"{a}-01-01"); A, B = [], []
        for p in gr:
            k = (g >= "2003-01-01") & (g < fine - pd.Timedelta(days=2 * H + 2)) & val[p].to_numpy() & Y[p].notna().to_numpy(); A.append(X[p][k]); B.append(Y[p][k])
        A, B = pd.concat(A), pd.concat(B).clip(-3, 3); s = A.std() + 1e-9; A0 = A.fillna(0) / s
        r = Ridge(alpha=len(A) * .05, fit_intercept=False).fit(A0, B); nc = [c for c in A if c not in ("cal", "mese")]; r2 = Ridge(alpha=len(A) * .05, fit_intercept=False).fit(A0[nc], B)
        t = HGB(max_iter=120, learning_rate=.03, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=10, random_state=1).fit(A0, B)
        for p in gr:
            k = g.year == a; x = X[p][k].fillna(0) / s; pr["retta"].loc[k, p] = r.predict(x); pr["alberi"].loc[k, p] = t.predict(x); pr["retta_nocal"].loc[k, p] = r2.predict(x[nc])
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
for m, d in pr.items():
    d.to_parquet(TMP / f"tmp/prev_{m}_{H}.parquet"); w = (d / d.abs().expanding(250).mean().shift(1)).clip(-2.5, 2.5); w = w.rolling(H).mean(); pn = w.shift(1) * z
    print(m, H); print(pd.DataFrame({n: {**pn[a:b].apply(sh).round(2), **{k: round(sh(pn[c].mean(axis=1)[a:b]), 2) for k, c in GR.items()}, "tutte": round(sh(pn.mean(axis=1)[a:b]), 2)} for n, a, b in (("07-11", "2007", "2011"), ("12-15", "2012", "2015"), ("16-20", "2016", "2020"), *[(str(y), str(y), str(y)) for y in range(2016, 2021)])}).T.to_string())
