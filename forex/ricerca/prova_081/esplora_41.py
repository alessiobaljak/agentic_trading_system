"""Prova 081, quarantunesimo giro: il modello di solo prezzo con più orizzonti insieme, più passato (cambi ufficiali dal 1999 per insegnare), memoria che sfuma, riallenamento più o meno fitto."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.lab import prova, sh
N9 = rc.NOVE; P = rc.prezzi().reindex(rc.GG).ffill(); b = ar.cambi_bce(); X = pd.DataFrame({k: np.log(b["USD"]) - (np.log(b[k]) if k != "EUR" else 0) for k in N9}); LUN = pd.bdate_range("1999-01-04", ar.FINE); X = X.reindex(LUN).ffill(limit=5)
def tensore(p, indice, lungo):
    v, r = rc.volatilita(p), p.diff(); dol = -r.mean(axis=1); e = dict(halflife=60, min_periods=40); be = lambda x: r.mul(x, axis=0).ewm(**e).mean().div((x ** 2).ewm(**e).mean(), axis=0); pr = r - be(dol).mul(dol, axis=0)
    F = [(p - p.shift(k)) / v for k in (1, 5, 10, 21, 42, 63, 126, 252)] + [(p - p.rolling(k).mean()) / v for k in (20, 60, 130, 260)] + [pr.rolling(k).sum() / v for k in (21, 63, 126)] + [p - p.rolling(250).max(), p - p.rolling(250).min(), v, np.log(v / v.shift(21)), r.rolling(60).skew(), r.rolling(250).skew(), r.rolling(21).max() / v, r.rolling(21).min() / v, be(dol)] + lungo
    return np.stack([f.sub(f.mean(axis=1), axis=0).div(f.std(axis=1).replace(0, np.nan), axis=0).clip(-3, 3).reindex(indice).fillna(0.0).to_numpy() for f in F], axis=2)
L = [(X - X.rolling(256 * a, min_periods=200).mean()).shift(1) for a in (1, 3, 5)]; A = tensore(P, rc.GG, [f.reindex(rc.GG) for f in L]); AV = tensore(X, LUN, L); K = A.shape[2]
def esito(p, av): y = (p.shift(-av) - p) / rc.volatilita(p) / np.sqrt(av / 260); return y.sub(y.mean(axis=1), axis=0).clip(-4, 4).to_numpy()
def mod(av, freno=1.0, mesi=6, dal=2015, meta=None, vecchio=0.0):
    """vecchio = peso dato agli esempi 2000-2014 dei cambi ufficiali; meta = anni in cui il peso di un esempio si dimezza."""
    y, yv = esito(P, av), esito(X, av); out = np.zeros((len(rc.GG), 9)); i0 = rc.GG.searchsorted(pd.Timestamp(f"{dal}-01-01")); iv0, iv1 = LUN.searchsorted(pd.Timestamp("2000-06-01")), LUN.searchsorted(pd.Timestamp("2014-12-01"))
    for t in pd.date_range("2016-01-01", ar.FINE, freq=f"{mesi}MS"):
        da, a = rc.GG.searchsorted(t), rc.GG.searchsorted(t + pd.DateOffset(months=mesi)); pz = [(A[i0:da - av - 1], y[i0:da - av - 1], rc.GG[i0:da - av - 1], 1.0)] + ([(AV[iv0:iv1], yv[iv0:iv1], LUN[iv0:iv1], vecchio)] if vecchio else []); M, c, n = np.zeros((K, K)), np.zeros(K), 0.0
        for q, e, g, w in pz: pe = w * (0.5 ** ((t - g).days / 365 / meta) if meta else np.ones(len(g))); pe = np.repeat(np.asarray(pe, float), 9); q, e = q.reshape(-1, K), e.ravel(); ok = np.isfinite(e); q, e, pe = q[ok], e[ok], pe[ok]; M += (q * pe[:, None]).T @ q; c += (q * pe[:, None]).T @ e; n += pe.sum()
        out[da:a] = A[da:a] @ np.linalg.solve(M + freno * n * np.eye(K), c)
    return rc.fra_valute(pd.DataFrame(out, index=rc.GG, columns=N9))
def val(nome, s):
    w = s / rc.volatilita(P); w = w.sub(w.mean(axis=1), axis=0).fillna(0.0).ewm(halflife=8).mean(); x = prova(rc.al_rischio(w, P, .10), "L"); return {"nome": nome, "netto": sh(x), "dal 2017": sh(x["2017":]), **{str(a): x[str(a)].sum() * 100 for a in range(2016, 2021)}}
if __name__ == "__main__":
    R = [val(f"solo {a}", mod(a)) for a in (3, 5, 10, 21, 42)]; R.append(val("insieme 5 10 21", sum(mod(a) for a in (5, 10, 21)))); R.append(val("insieme 3 5 10 21 42", sum(mod(a) for a in (3, 5, 10, 21, 42))))
    for m in (1, 3, 12): R.append(val(f"10 riallenato ogni {m} mesi", mod(10, mesi=m)))
    for d in (2014, 2016): R.append(val(f"10 dal {d}", mod(10, dal=d))) if d < 2016 else None
    for w in (.1, .3, 1.0): R.append(val(f"10 col passato lungo peso {w}", mod(10, vecchio=w))); R.append(val(f"5+10+21 col passato lungo peso {w}", sum(mod(a, vecchio=w) for a in (5, 10, 21))))
    for h in (2, 4, 8): R.append(val(f"10 passato lungo, metà in {h} anni", mod(10, vecchio=1.0, meta=h))); R.append(val(f"10 dal 2015, metà in {h} anni", mod(10, meta=h)))
    print(pd.DataFrame(R).set_index("nome").round(2).to_string())
