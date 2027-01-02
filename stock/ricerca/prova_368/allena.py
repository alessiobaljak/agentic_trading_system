"""Prova 368: le quattro famiglie di modelli, in avanti a finestra, e come si uniscono. Riprendibile a ogni modello."""
import json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor

D = Path(__file__).resolve().parents[1] / "dati"
OUT = D / "p368"
ANNI = range(2019, 2025)
MODELLI = [("alberi", 1), ("rete", 1), ("rete", 2), ("rete", 3), ("casuali", 1), ("casuali", 2), ("retta", 0)]
FAMIGLIE = ["alberi", "rete", "casuali", "retta"]
D_COL = slice(286, 464)


class Dati:
    def __init__(self):
        self.X = np.load(OUT / "X.npy", mmap_mode="r")
        self.E = np.load(OUT / "E.npy")
        self.righe = pd.read_parquet(OUT / "righe.parquet")
        cal = pd.DatetimeIndex(np.load(OUT / "conto.npz", allow_pickle=False)["cal"])
        self.cal = cal; self.T = len(cal)
        t = self.righe.t.to_numpy(); self.t = t
        esec = np.where(t + 1 < self.T, cal.year.to_numpy()[np.minimum(t + 1, self.T - 1)], 0)
        self.anno_esec = esec
        self.anno = cal.year.to_numpy()[t]
        self.T_Y = {a: int(np.searchsorted(cal.values, np.datetime64(f"{a}-01-01"))) for a in ANNI}

    def allenamento(self, a, H, y):
        """Righe da cui imparare per l'anno a: distacco di 21 sedute oltre la fine dell'obiettivo."""
        TY = self.T_Y[a]
        m = (self.anno >= 2017) & (self.t % 5 == 0) & (self.t + 1 + H <= TY - 21) & np.isfinite(y) & (self.righe[f"usc{H}"].to_numpy() < TY)
        return np.flatnonzero(m)

    def matrice(self, idx, mu, sd, cols):
        X = np.empty((len(idx), 480), np.float32)
        for a in range(0, len(idx), 50_000):
            X[a:a + 50_000, :464] = self.X[idx[a:a + 50_000]]
        X[:, 464:] = np.nan_to_num(np.clip((self.E[idx] - mu) / sd, -3, 3) / math.sqrt(12)).astype(np.float32)
        return X if cols is None else X[:, cols]


def retta(Xtr, y, Xte, seme):
    """(Z'Z/n + 0,001 I) b = Z'y/n, senza media; con seme aggiunge 1.000 trasformazioni casuali."""
    p = Xtr.shape[1]
    if seme:
        rng = np.random.default_rng(seme)
        W = rng.normal(0, math.sqrt(12 / p), (p, 1000)).astype(np.float32); a = rng.normal(0, 1, 1000).astype(np.float32)

    def Z(x):
        return np.hstack([x, np.maximum(0, x @ W + a)]) if seme else x
    K = p + (1000 if seme else 0)
    S = np.zeros((K, K)); sz = np.zeros(K); zy = np.zeros(K)
    y = y.astype(np.float32)
    for i in range(0, len(y), 20_000):
        z = Z(Xtr[i:i + 20_000])
        S += z.T @ z; sz += z.sum(0, dtype=np.float64); zy += z.T @ y[i:i + 20_000]
    n = len(y); mu = sz / n; ym = float(y.mean(dtype=np.float64))
    beta = np.linalg.solve(S / n - np.outer(mu, mu) + 0.001 * np.eye(K), zy / n - mu * ym)
    return np.concatenate([(Z(Xte[i:i + 20_000]) - mu) @ beta + ym for i in range(0, len(Xte), 20_000)])


def modello(fam, seme, Xtr, y, Xte):
    if fam == "alberi":
        m = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=1000,
                                          l2_regularization=1.0, max_features=0.5, early_stopping=False, random_state=seme)
    elif fam == "rete":
        m = MLPRegressor(hidden_layer_sizes=(64, 32, 16), alpha=1e-3, batch_size=2048, learning_rate_init=1e-3,
                         max_iter=15, early_stopping=False, random_state=seme)
    else:
        return retta(Xtr, y, Xte, seme)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m.fit(Xtr, y)
    return m.predict(Xte)


def procedimento(d, y, cartella, cols=None, diario=lambda s: None):
    """y = {5: obiettivo, 21: obiettivo}. Un file per (anno, durata, modello); quelli già scritti si saltano."""
    cartella.mkdir(parents=True, exist_ok=True)
    ftempi = cartella / "tempi.json"
    tempi = json.loads(ftempi.read_text()) if ftempi.exists() else {}
    for a in ANNI:
        for H in (5, 21):
            manca = [(f, s) for f, s in MODELLI if not (cartella / f"{a}_{H}_{f}{s}.npy").exists()]
            if not manca:
                continue
            t0 = time.time()
            tr = d.allenamento(a, H, y[H]); te = np.flatnonzero(d.anno_esec == a)
            mu, sd = np.nanmean(d.E[tr], 0), np.nanstd(d.E[tr], 0)
            sd = np.where(sd > 0, sd, 1)
            Xtr, Xte = d.matrice(tr, mu, sd, cols), d.matrice(te, mu, sd, cols)
            tempi[f"{a}_{H}_matrici"] = time.time() - t0
            for f, s in manca:
                t1 = time.time()
                p = modello(f, s, Xtr, y[H][tr].astype(np.float32), Xte)
                nome = cartella / f"{a}_{H}_{f}{s}.npy"
                np.save(str(nome) + ".tmp.npy", p.astype(np.float32)); Path(str(nome) + ".tmp.npy").rename(nome)
                tempi[f"{a}_{H}_{f}{s}"] = time.time() - t1
                ftempi.write_text(json.dumps(tempi))
            diario(f"anno {a}, durata {H}: righe imparate {len(tr)}, previste {len(te)}, {time.time() - t0:.0f}s")
    return sum(tempi.values())


def posto(v, t):
    g = pd.Series(v).groupby(t)
    r = g.rank().to_numpy(); n = g.transform("count").to_numpy()
    return np.where(np.isfinite(v), (r - 1) / np.maximum(n - 1, 1) - 0.5, np.nan)


def unisci(d, cartella):
    """Rende il punteggio finale s (col beta tolto) e i punteggi per famiglia e durata."""
    n = len(d.righe); parti = {}
    for H in (5, 21):
        for f in FAMIGLIE:
            v = np.full(n, np.nan)
            for a in ANNI:
                te = np.flatnonzero(d.anno_esec == a)
                v[te] = np.mean([np.load(cartella / f"{a}_{H}_{f}{s}.npy") for ff, s in MODELLI if ff == f], axis=0)
            parti[f"{f}_{H}"] = posto(v, d.t)
        parti[f"s_{H}"] = posto(np.mean([parti[f"{f}_{H}"] for f in FAMIGLIE], axis=0), d.t)
    s = posto((parti["s_5"] + parti["s_21"]) / 2, d.t)
    parti["s_prima"] = s
    x = pd.DataFrame({"t": d.t, "s": s, "b": d.righe.b.to_numpy()})
    x.loc[~(np.isfinite(x.s) & np.isfinite(x.b)), ["s", "b"]] = np.nan
    g = x.groupby("t")
    dx = x.b - g.b.transform("mean"); dy = x.s - g.s.transform("mean")
    pend = (dx * dy).groupby(x.t).transform("sum") / (dx * dx).groupby(x.t).transform("sum")
    parti["s"] = posto((dy - pend * dx).to_numpy(), d.t)
    return parti["s"], parti


def correlazioni(d, parti, etichetta):
    """Correlazione per giorno (di posti) fra previsione ed esito, media per anno."""
    out = []
    t = d.t
    for H in (5, 21):
        y = d.righe[f"y{H}"].to_numpy(float)
        intero = t + 1 + H < d.T
        for nome in [f"{f}_{H}" for f in FAMIGLIE] + [f"s_{H}", "s"]:
            m = intero & np.isfinite(y) & np.isfinite(parti[nome])
            x = pd.DataFrame({"t": t[m], "p": parti[nome][m], "y": y[m]})
            x["p"] = x.groupby("t").p.rank(); x["y"] = x.groupby("t").y.rank()
            ic = x.groupby("t")[["p", "y"]].corr().iloc[0::2, 1].droplevel(1)
            for a, v in ic.groupby(d.cal.year[ic.index.to_numpy() + 1]):
                out.append(dict(procedimento=etichetta, previsione=nome, durata=H, anno=int(a), correlazione=float(v.mean()), giorni=len(v)))
    return out
