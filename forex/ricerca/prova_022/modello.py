"""Righe (cosa guarda il programma), specchio, regressione con freno rifatta ogni anno."""
import numpy as np
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_022.comune import *

VALUTE = sorted({c[:3] for c in TUTTE} | {c[3:] for c in TUTTE})
FINESTRA = {4: 30, 1: 720}
RITARDI_MOV = (1, 2, 6, 30, 120)


def nomi(dur):
    ore = [f"ora_{(17 + k * dur) % 24}" for k in range(24 // dur) if scambiabile(np.array([primo_giorno(2016) // 7 * 7 + 4]) * (24 // dur) + k, dur)[0]]
    return ([f"{a}_{i}" for i in range(1, 7) for a in ("corpo", "sopra", "sotto", "ampiezza")] + [f"mov_{k}" for k in RITARDI_MOV] + ["posto_6", "posto_30"]
            + ["dal_massimo_ieri", "dal_minimo_ieri", "base_1", "base_6", "quota_1", "quota_6"] + ore + [f"giorno_{i}" for i in range(5)])


def specchio(dur):
    """Specchio di una riga: x_rovesciato = segno * x[ordine]."""
    n = nomi(dur)
    ordine, segno = np.arange(len(n)), np.ones(len(n), np.float32)
    scambi = {"sopra": "sotto", "sotto": "sopra", "base": "quota", "quota": "base", "dal_massimo_ieri": "dal_minimo_ieri", "dal_minimo_ieri": "dal_massimo_ieri"}
    for j, x in enumerate(n):
        p, _, i = x.rpartition("_")
        if x in scambi:
            ordine[j] = n.index(scambi[x])
        elif p in scambi:
            ordine[j] = n.index(f"{scambi[p]}_{i}")
        if p in ("corpo", "mov", "posto"):
            segno[j] = -1
    return ordine, segno


def _valide(t, dur):
    v = t["n"] >= 15 * dur
    return {k: (a[v] if k == "slot" else a[v].astype(np.float64)) for k, a in t.items() if k in ("slot", "o", "h", "l", "c")}


def _passo(V, dur):
    N = FINESTRA[dur]
    s = np.r_[0.0, np.cumsum(V["h"] - V["l"])]
    p = np.full(len(V["slot"]), np.nan)
    if len(p) >= N:
        p[N - 1:] = (s[N:] - s[:-N]) / N
    return p


def costruisci(tab, dur, bersagli=None):
    """tab[coppia] = (candele, giorni). bersagli = caselle per cui fare le righe (se None: tutte quelle scambiabili con almeno un minuto).
    Ogni dato di una riga viene solo da candele di caselle precedenti; y e gli indicatori valida / entra riguardano la candela bersaglio."""
    n_g = 24 // dur
    V = {c: _valide(tab[c][0], dur) for c in tab}
    P = {c: _passo(V[c], dur) for c in tab}
    base = min(v["slot"][0] for v in V.values() if len(v["slot"]))
    fine = max(v["slot"][-1] for v in V.values() if len(v["slot"])) + 2
    if bersagli is not None:
        fine = max(fine, int(np.max(bersagli)) + 2)
    G = int(fine - base)
    somma = {k: np.zeros((G, len(VALUTE)), np.float32) for k in (1, 6)}
    conta = {k: np.zeros((G, len(VALUTE)), np.int16) for k in (1, 6)}
    mov = {}
    for c in tab:
        v, p = V[c], P[c]
        a, b = VALUTE.index(c[:3]), VALUTE.index(c[3:])
        for k in (1, 6):
            m = np.full(len(p), np.nan)
            m[k:] = (v["c"][k:] - v["c"][:-k])
            with np.errstate(invalid="ignore", divide="ignore"):
                m = m / np.where(p > 0, p, np.nan)
            ok = np.isfinite(m)
            i = (v["slot"][ok] - base).astype(np.int64)
            for val, sg in ((a, 1), (b, -1)):
                somma[k][i, val] += sg * m[ok].astype(np.float32)
                conta[k][i, val] += 1
            mov[c, k] = m
    out = {}
    nn = nomi(dur)
    ore_k = [k for k in range(n_g) if scambiabile(np.array([primo_giorno(2016) // 7 * 7 + 4]) * n_g + k, dur)[0]]
    for ci, c in enumerate(TUTTE):
        if c not in tab:
            continue
        t, dg = tab[c]
        v, p = V[c], P[c]
        s = t["slot"] if bersagli is None else np.asarray(bersagli, np.int64)
        s = s[scambiabile(s, dur)]
        vs = v["slot"]
        j = np.searchsorted(vs, s - 1)
        ok = (j < len(vs)) & (vs[np.minimum(j, len(vs) - 1)] == s - 1)
        s, j = s[ok], j[ok]
        gb = s // n_g
        d = np.searchsorted(dg["g"], gb) - 1
        ok = (j >= max(120, FINESTRA[dur] - 1)) & (d >= 0)
        s, j, d, gb = s[ok], j[ok], d[ok], gb[ok]
        ok = p[j] > 0
        s, j, d, gb = s[ok], j[ok], d[ok], gb[ok]
        ps = p[j]
        X = np.zeros((len(s), len(nn)), np.float32)
        o, h, l, cl = v["o"], v["h"], v["l"], v["c"]
        q = 0
        for i in range(6):
            r = j - i
            for z in (cl[r] - o[r], h[r] - np.maximum(o[r], cl[r]), np.minimum(o[r], cl[r]) - l[r], h[r] - l[r]):
                X[:, q] = z / ps
                q += 1
        for k in RITARDI_MOV:
            X[:, q] = (cl[j] - cl[j - k]) / ps
            q += 1
        for k in (6, 30):
            mx, mn = h[j].copy(), l[j].copy()
            for i in range(1, k):
                mx = np.maximum(mx, h[j - i])
                mn = np.minimum(mn, l[j - i])
            X[:, q] = np.where(mx > mn, (cl[j] - mn) / np.where(mx > mn, mx - mn, 1) - 0.5, 0)
            q += 1
        X[:, q] = (dg["H"][d].astype(np.float64) - cl[j]) / ps
        X[:, q + 1] = (cl[j] - dg["L"][d].astype(np.float64)) / ps
        q += 2
        a, b = VALUTE.index(c[:3]), VALUTE.index(c[3:])
        i = (s - 1 - base).astype(np.int64)
        for val, sg in ((a, 1), (b, -1)):
            for k in (1, 6):
                mio = mov[c, k][j]
                ho = np.isfinite(mio)
                resto = somma[k][i, val] - np.where(ho, sg * np.nan_to_num(mio).astype(np.float32), 0)
                num = conta[k][i, val] - ho
                X[:, q] = np.where(num > 0, resto / np.maximum(num, 1), 0)
                q += 1
        for k in ore_k:
            X[:, q] = (s % n_g) == k
            q += 1
        for w in range(5):
            X[:, q] = ((gb + 3) % 7) == w
            q += 1
        assert q == len(nn)
        # bersaglio
        ct = t["slot"]
        u = np.searchsorted(ct, s)
        c_ = np.minimum(u, len(ct) - 1)
        c_e = (u < len(ct)) & (ct[c_] == s)
        valida = c_e & (t["n"][c_] >= 15 * dur)
        y = np.where(valida, np.clip((t["c"][c_].astype(np.float64) - t["o"][c_]) / ps, -5, 5), 0)
        out[c] = {"slot": s, "X": np.nan_to_num(X), "y": y.astype(np.float32), "valida": valida, "entra": c_e & t["entra"][c_],
                  "passo": ps, "anno": anno_di(gb), "coppia": ci}
    return out


def colonne(dur, versione):
    n = nomi(dur)
    if versione != "C":
        return np.arange(len(n))
    return np.array([j for j, x in enumerate(n) if x.split("_")[0] in ("corpo", "sopra", "sotto", "ampiezza", "ora", "giorno")])


def impara(R, dur, versione, gruppo, mescola=False):
    """Un modello per anno 2016..2024 con tutto ciò che c'è prima; soglia = 97° percentile di |previsione| sugli esempi del gruppo."""
    ordine, segno = specchio(dur)
    col = colonne(dur, versione)
    k = len(ordine)
    anni = range(2013, 2024)
    G = {a: np.zeros((k, k)) for a in anni}
    g = {a: np.zeros(k) for a in anni}
    s = {a: np.zeros(k) for a in anni}
    n = {a: 0 for a in anni}
    rng = np.random.default_rng(SEME)
    Y = {c: R[c]["y"] for c in R}
    if mescola:
        for a in anni:
            maschere = {c: (R[c]["anno"] == a) & R[c]["valida"] for c in R}
            tutti = np.concatenate([R[c]["y"][maschere[c]] for c in R])
            rng.shuffle(tutti)
            p = 0
            for c in R:
                m = maschere[c]
                if c not in Y or Y[c] is R[c]["y"]:
                    Y[c] = R[c]["y"].copy()
                Y[c][m] = tutti[p:p + m.sum()]
                p += m.sum()
    for c in R:
        for a in anni:
            m = (R[c]["anno"] == a) & R[c]["valida"]
            if not m.any():
                continue
            X = R[c]["X"][m].astype(np.float64)
            y = Y[c][m].astype(np.float64)
            M = X[:, ordine] * segno
            G[a] += X.T @ X + M.T @ M
            g[a] += X.T @ y - M.T @ y
            s[a] += X.sum(0) + M.sum(0)
            n[a] += 2 * len(y)
    modelli = {}
    for anno in ANNI:
        N = sum(n[a] for a in anni if a < anno)
        SG = sum(G[a] for a in anni if a < anno)[np.ix_(col, col)]
        sg = sum(g[a] for a in anni if a < anno)[col]
        mu = sum(s[a] for a in anni if a < anno)[col] / N
        var = np.diag(SG) / N - mu ** 2
        sd = np.where(var > 1e-12, np.sqrt(np.maximum(var, 0)), 1.0)
        A = (SG - N * np.outer(mu, mu)) / np.outer(sd, sd)
        w = np.linalg.solve(A + 0.01 * N * np.eye(len(col)), sg / sd)
        mod = {"mu": mu, "sd": sd, "w": w, "col": col, "N": N // 2}
        P = [np.abs(prevedi(mod, R[c]["X"][(R[c]["anno"] < anno) & R[c]["valida"]])) for c in R if c in gruppo]
        mod["soglia"] = float(np.quantile(np.concatenate(P), 0.97))
        modelli[anno] = mod
    return modelli


def prevedi(mod, X):
    return ((X[:, mod["col"]] - mod["mu"]) / mod["sd"]) @ mod["w"]
