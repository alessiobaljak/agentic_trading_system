"""Prova 189 (REGOLE.md): quanto dipende dal caso la 176 V2. Solo 2018-2024.
Uso: python3 -m stock.ricerca.prova_189.misura righe | controlli | modelli [processi] | conto"""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import conto

RIS = Path(__file__).with_name("risultati"); D = Q.DATI / "p189"; D.mkdir(exist_ok=True); ANNI = range(2018, 2025); SEMI = range(101, 151)
FAM = {"notti passate": ["notte5", "notte21", "notte63", "notte252", "ultima_notte"], "giorni passati": ["giorno5", "giorno21", "giorno63", "giorno252"], "rendimenti": ["oggi", "ieri", "r5", "r21", "r252"],
       "ultima ora": ["giu_r", "q15", "q30"], "carattere": ["osc", "scambi", "vol", "max", "scarto"], "calendario": ["dow", "lungo"], "prezzo": ["prezzo"]}
assert sorted(sum(FAM.values(), [])) == sorted(T.F)


def righe():
    from stock.ricerca.prova_188 import prova as P8
    X = P8.pannello_completo(); Z = pd.concat([P8.righe(X, gr) for gr in (500, 1500)], ignore_index=True); Z[["g", "sim"] + T.F].to_parquet(D / "righe.parquet"); print(Z.shape)


def tavola(): return pd.read_parquet(TAV["sviluppo"])


def misura(Z0, p):
    x, inv = conto(prudente(Z0.assign(V2=p)), 1e4, 1, 25, 1e-4); return x, inv


def riga(x):
    v = (1 + x).cumprod(); a = pd.Series({k: (1 + y).prod() - 1 for k, y in x.groupby(x.index.year)}); m = x.groupby(x.index.to_period("M")).apply(lambda y: (1 + y).prod() - 1)
    return {"annuo": 100 * (v.iloc[-1] ** (252 / len(x)) - 1), "discesa": 100 * (v / v.cummax().clip(lower=1) - 1).min(), "anno peggiore": 100 * a.min(), "mesi buoni": 100 * (m > 0).mean(), "notti buone": 100 * (x > 0).mean(), **{str(k): 100 * y for k, y in a.items()}}


def controlli():
    import joblib
    Z0 = tavola(); R = pd.read_parquet(D / "righe.parquet"); assert len(R) == len(Z0) and (R.g.to_numpy() == Z0.g.to_numpy()).all() and (R.sim.to_numpy() == Z0.sim.to_numpy()).all(); print("1. stesse righe:", len(R))
    p = np.zeros(len(R)); y = R.g.dt.year.to_numpy()
    for a in ANNI: r = y == a; X = R.loc[r, T.F].to_numpy("float32"); p[r] = sum(m.predict(X) for m in joblib.load(Q.DATI / "p176" / f"v2_{a}.joblib")) / 5
    print("2. differenza massima dalle previsioni della V2:", np.abs(p - Z0.V2.to_numpy()).max()); x, _ = misura(Z0, p); print({k: round(v, 2) for k, v in riga(x).items()})


def compiti():
    L = [("tutte", list(range(s, s + 5)), a) for s in range(101, 151, 5) for a in ANNI]; return L + [(f, list(range(101, 106)), a) for f in FAM for a in ANNI]


def nome(f, s, a): return D / f"{f.replace(' ', '_')}_{s}_{a}.npy"


def lavoro(f, semi, a):
    from sklearn.ensemble import HistGradientBoostingRegressor
    if all(nome(f, s, a).exists() for s in semi): return f, semi[0], a
    col = [c for c in T.F if c not in FAM.get(f, [])]; B = I.leggi("sviluppo"); y = B.g.dt.year; gt = np.sort(B.g[y < a].unique()); r = (y < a) & (B.g <= gt[-6]) & B.y.notna(); t = (B.y[r] - B.nspy[r]).clip(-.05, .05).to_numpy("float32"); X = B.loc[r, col].to_numpy("float32"); del B
    R = pd.read_parquet(D / "righe.parquet", columns=["g"] + col); Xc = R.loc[R.g.dt.year == a, col].to_numpy("float32"); del R
    for s in semi: np.save(nome(f, s, a), HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t).predict(Xc).astype("float32"))
    return f, semi[0], a


def modelli(processi="4"):
    L = compiti(); print(len(L), "gruppi", flush=True)
    with ProcessPoolExecutor(int(processi)) as ex:
        for k, z in enumerate(as_completed([ex.submit(lavoro, *c) for c in L]), 1): print(k, *z.result(), flush=True)


def previsione(f, semi, anno):
    p = np.zeros(len(anno))
    for a in ANNI: p[anno == a] = sum(np.load(nome(f, s, a)).astype("float64") for s in semi) / len(semi)
    return p


def conto_tutto():
    Z0 = tavola(); anno = Z0.g.dt.year.to_numpy(); spy = pd.read_parquet(Q.DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc; S, R = {}, {}; g = lambda s, n: list(range(s, s + n))
    casi = {**{f"gruppo {s}-{s+4}": ("tutte", g(s, 5)) for s in range(101, 151, 5)}, **{f"seme {s}": ("tutte", [s]) for s in SEMI}, "25 semi 101-125": ("tutte", g(101, 25)), "25 semi 126-150": ("tutte", g(126, 25)), "50 semi": ("tutte", g(101, 50)), **{f"senza {f}": (f, g(101, 5)) for f in FAM}}
    for k, (f, s) in casi.items():
        x, inv = misura(Z0, previsione(f, s, anno)); S[k] = x; R[k] = {**riga(x), "investito": inv}
        if not k.startswith("seme"): print(k, {a: round(R[k][a], 1) for a in ("annuo", "discesa", "anno peggiore", "mesi buoni")}, flush=True)
    b = spy.reindex(S["50 semi"].index).fillna(0); R["SPY"] = riga(b); R = pd.DataFrame(R).T; R.to_csv(RIS / "misure.csv", float_format="%.3f"); pd.DataFrame(S).drop(columns=[k for k in S if k.startswith("seme")]).to_csv(RIS / "serie.csv.gz", float_format="%.7f")
    q = lambda v: {"minimo": round(v.min(), 1), "mediana": round(v.median(), 1), "massimo": round(v.max(), 1)}
    for n in ("gruppo", "seme"): X = R[R.index.str.startswith(n)]; print(n, {c: q(X[c]) for c in ("annuo", "discesa", "anno peggiore", "mesi buoni")})
    print("SPY", R.loc["SPY"].round(1).to_dict()); print((R[R.index.str.startswith("senza")][["annuo", "discesa"]] - R.loc["gruppo 101-105", ["annuo", "discesa"]]).round(1).to_string())
    x = np.log1p(S["50 semi"].to_numpy()); w = np.log1p(b.to_numpy()); n = len(x); rng = np.random.default_rng(1); A, W = [], []
    for _ in range(5000): i = (rng.integers(0, n, n // 20 + 1)[:, None] + np.arange(20)).ravel()[:n] % n; A.append(x[i].mean()); W.append(w[i].mean())
    A, W = (100 * (np.exp(252 * np.array(v)) - 1) for v in (A, W)); C = {"annuo 5-50-95": np.percentile(A, [5, 50, 95]).round(1).tolist(), "meno SPY 5-50-95": np.percentile(A - W, [5, 50, 95]).round(1).tolist(), "quota sopra lo SPY": round(float((A > W).mean()), 4)}; print(C); pd.Series(C).to_json(RIS / "tempo.json")


if __name__ == "__main__": {"righe": righe, "controlli": controlli, "modelli": modelli, "conto": conto_tutto}[sys.argv[1]](*sys.argv[2:])
