"""Prova 081, quarantaquattresimo giro: lo stesso modello di solo prezzo con più valute (emergenti comprese), con il solo addestramento sulle nove o su tutte, e sui 48 cambi uno per uno."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.lab import prova, sh, VAL
SL = [v for v in VAL if v != "TRY"]; P = lab.prezzi("L").reindex(rc.GG).ffill(); b = ar.cambi_bce(); X = pd.DataFrame({k: np.log(b["USD"]) - (np.log(b[k]) if k != "EUR" else 0) for k in VAL})
def misure(p):
    v, r = p.diff().ewm(halflife=30, min_periods=40).std() * 260 ** .5, p.diff(); dol = -r[rc.NOVE].mean(axis=1); e = dict(halflife=60, min_periods=40); be = lambda x: r.mul(x, axis=0).ewm(**e).mean().div((x ** 2).ewm(**e).mean(), axis=0); pr = r - be(dol).mul(dol, axis=0)
    return v, [(p - p.shift(k)) / v for k in (1, 5, 10, 21, 42, 63, 126, 252)] + [(p - p.rolling(k).mean()) / v for k in (20, 60, 130, 260)] + [pr.rolling(k).sum() / v for k in (21, 63, 126)] + [p - p.rolling(250).max(), p - p.rolling(250).min(), v, np.log(v / v.shift(21)), r.rolling(60).skew(), r.rolling(250).skew(), r.rolling(21).max() / v, r.rolling(21).min() / v, be(dol)] + [rc.ieri(X[p.columns] - X[p.columns].rolling(256 * a, min_periods=200).mean()) for a in (1, 3, 5)]
def mod(col, allena=None, orizzonti=(5, 10, 21), passi=(1, 3, 6), freno=1.0, meta=1.0):
    p = P[col]; v, F = misure(p); A = np.stack([f.sub(f.mean(axis=1), axis=0).div(f.std(axis=1).replace(0, np.nan), axis=0).clip(-3, 3).reindex(rc.GG).fillna(0.0).to_numpy() for f in F], axis=2); K = A.shape[2]; i0 = rc.GG.searchsorted(pd.Timestamp("2015-01-01")); tot = 0; al = [col.index(c) for c in (allena or col)]
    for av in orizzonti:
        y = (p.shift(-av) - p) / v / np.sqrt(av / 260); y = y.sub(y.mean(axis=1), axis=0).clip(-4, 4).to_numpy()
        for m in passi:
            out = np.zeros(p.shape)
            for t in pd.date_range("2016-01-01", ar.FINE, freq=f"{m}MS"):
                da, a = rc.GG.searchsorted(t), rc.GG.searchsorted(t + pd.DateOffset(months=m)); u = slice(i0, da - av - 1); pe = np.repeat(.5 ** ((t - rc.GG[u]).days.to_numpy() / 365 / meta), len(al)); q, e = A[u][:, al].reshape(-1, K), y[u][:, al].ravel(); ok = np.isfinite(e); q, e, pe = q[ok], e[ok], pe[ok]; out[da:a] = A[da:a] @ np.linalg.solve((q * pe[:, None]).T @ q + freno * pe.sum() * np.eye(K), (q * pe[:, None]).T @ e)
            o = pd.DataFrame(out, index=rc.GG, columns=col); tot = tot + lab.z(o).fillna(0.0)
    return lab.z(tot).clip(-2.5, 2.5).fillna(0.0), v
def val(nome, s, v, lis=8):
    w = s / v[s.columns]; w = w.sub(w.mean(axis=1), axis=0).fillna(0.0).ewm(halflife=lis).mean(); w = lab.a_rischio(w, "L", .10); x, d = prova(w, "L", True); return {"nome": nome, "lordo": sh(d.prezzo + d.interesse), "netto": sh(x), "dal 2017": sh(x["2017":]), **{str(a): x[str(a)].sum() * 100 for a in range(2016, 2021)}, "leva": w.abs().sum(axis=1).mean()}
R = []
for nome, c, al in (("nove", rc.NOVE, None), ("quindici", SL, None), ("quindici, allenate sulle nove", SL, rc.NOVE), ("dodici (con PLN HUF CZK)", rc.NOVE + ["PLN", "HUF", "CZK"], None), ("undici (con MXN ZAR)", rc.NOVE + ["MXN", "ZAR"], None), ("dieci (con SGD)", rc.NOVE + ["SGD"], None)):
    s, v = mod(c, al); R.append(val(nome, s, v)); R.append(val(nome + ", scambia solo le nove", s[rc.NOVE], v)) if c is not rc.NOVE else None
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
