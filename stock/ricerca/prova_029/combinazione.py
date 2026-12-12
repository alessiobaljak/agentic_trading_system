"""Prova 29: la combinazione dei segnali imparata solo sul passato (regole: REGOLE.md; letture: VERIFICA.md).
Tutte le funzioni sono pure e prendono un Pannello (come prova_018.fabbrica) e un dizionario di segnali, cosi' si provano su dati finti."""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.prova_018 import fabbrica as fb

ORIZZONTE = 21          # il bersaglio guarda 21 giorni di borsa avanti
MARGINE = 22            # si addestra solo con i giorni s <= R - 22: il bersaglio di s usa chiusure fino a s+21 <= R-1
MIN_GIORNI = 504
MIN_RIGHE_GIORNO = 50
LAMBDA = 1.0
SEME = 29
SOGLIA_T = 2.0
QUOTA, BANDA = 0.10, 0.20
FINESTRA_RISCHIO = 63


# ---------------------------------------------------------------------------------------------------- dati per l'addestramento
def settore_per_titolo(simboli, simbolo_cik: dict, cik_sic: dict) -> np.ndarray:
    """Id di settore (prime due cifre del SIC; senza SIC = 'altro' = 0). Settore di oggi usato sul passato (limite dichiarato)."""
    out = np.zeros(len(simboli), int)
    for i, s in enumerate(simboli):
        c = simbolo_cik.get(s)
        sic = cik_sic.get(c) if c is not None else None
        if sic:
            out[i] = int(str(int(sic)).zfill(4)[:2])
    return out


def _neutralizza(S: np.ndarray, valido: np.ndarray, settore: np.ndarray) -> np.ndarray:
    """Classifica normalizzata (da -0,5 a +0,5) fra i validi del giorno, poi meno la media del settore; i mancanti valgono 0."""
    r = pd.DataFrame(np.where(valido, S, np.nan)).rank(axis=1, method="average")
    n = valido.sum(1, keepdims=True).astype(float)
    v = (r.to_numpy() - 1) / np.where(n > 1, n - 1, 1) - 0.5
    v = np.where(valido, v, 0.0)
    g = settore.max() + 1
    uno = np.zeros((len(settore), g)); uno[np.arange(len(settore)), settore] = 1.0
    somma, conta = v @ uno, valido.astype(float) @ uno
    media = np.where(conta > 0, somma / np.where(conta > 0, conta, 1), 0.0)
    return np.where(valido, v - media[:, settore], 0.0)


def prepara(pann: fb.Pannello, segnali: dict, settore: np.ndarray):
    """(X, ok, nomi): X (T x N x K) float32 con le classifiche neutralizzate; ok (T x N) bool = ammesso, con chiusura e almeno un segnale."""
    nomi = list(segnali)
    T, N = pann.C.shape
    X = np.zeros((T, N, len(nomi)), np.float32)
    qualcuno = np.zeros((T, N), bool)
    base = pann.ammessi & np.isfinite(pann.C)
    for k, n in enumerate(nomi):
        S = segnali[n](pann)
        valido = base & np.isfinite(S)
        X[:, :, k] = _neutralizza(S, valido, settore)
        qualcuno |= valido
    return X, base & qualcuno, nomi


def bersaglio(pann: fb.Pannello, ok: np.ndarray) -> np.ndarray:
    """Rendimento dei 21 giorni dopo s meno la media degli ammessi dello stesso giorno. NaN dove non c'e'. Usa le chiusure s .. s+21."""
    Cf = pann.Cf
    T = Cf.shape[0]
    y = np.full(Cf.shape, np.nan)
    y[:T - ORIZZONTE] = Cf[ORIZZONTE:] / Cf[:T - ORIZZONTE] - 1
    y = np.where(np.isfinite(pann.C), y, np.nan)
    base = pann.ammessi & np.isfinite(y)
    media = np.nanmean(np.where(base, y, np.nan), axis=1, keepdims=True) if base.any() else 0
    return np.where(base, y - media, np.nan)


def date_di_ricalcolo(date: pd.DatetimeIndex) -> np.ndarray:
    """Indici del primo giorno di borsa di ogni mese."""
    m = date.to_period("M")
    return np.flatnonzero(np.r_[True, m[1:] != m[:-1]])


def giorni_addestramento(R: int, righe_giorno: np.ndarray) -> np.ndarray:
    """Giorni s usabili per il modello che entra in vigore al giorno R: s <= R-22, con abbastanza righe."""
    s = np.arange(0, max(0, R - MARGINE + 1))
    return s[righe_giorno[s] >= MIN_RIGHE_GIORNO]


# ---------------------------------------------------------------------------------------------------- i tre modelli
def punteggi(pann: fb.Pannello, X: np.ndarray, ok: np.ndarray, modello: str, log=None):
    """Matrice (T x N) dei punteggi (NaN dove non c'e' un modello o il titolo non e' ok) e i pesi medi dei segnali."""
    T, N, K = X.shape
    y = bersaglio(pann, ok)
    righe = ok & np.isfinite(y)
    nr = righe.sum(1)
    R_idx = date_di_ricalcolo(pann.date)
    out = np.full((T, N), np.nan, np.float32)
    pesi_tot, n_pesi = np.zeros(K), 0
    if modello in ("a", "b"):
        XtX, Xty = np.zeros((T, K + 1, K + 1)), np.zeros((T, K + 1))
        ic = np.full((T, K), np.nan)
        for s in range(T):
            if nr[s] < MIN_RIGHE_GIORNO:
                continue
            m = righe[s]
            A = np.hstack([X[s][m].astype(float), np.ones((m.sum(), 1))])
            yy = y[s][m]
            XtX[s], Xty[s] = A.T @ A, A.T @ yy
            Ac = A[:, :K] - A[:, :K].mean(0)
            yc = yy - yy.mean()
            den = np.sqrt((Ac ** 2).sum(0) * (yc ** 2).sum())
            ic[s] = np.where(den > 0, (Ac * yc[:, None]).sum(0) / np.where(den > 0, den, 1), np.nan)
        cXtX, cXty = np.cumsum(XtX, 0), np.cumsum(Xty, 0)
    for j, R in enumerate(R_idx):
        fine = R_idx[j + 1] if j + 1 < len(R_idx) else T
        gs = giorni_addestramento(R, nr)
        if len(gs) < MIN_GIORNI:
            continue
        if modello == "a":
            last = gs.max()     # i giorni validi sono tutti <= R-22; le somme cumulate sono su tutti i giorni fino a last
            pen = np.diag([LAMBDA] * K + [0.0])
            beta = np.linalg.solve(cXtX[last] + pen, cXty[last])
            w, b0 = beta[:K], beta[K]
            pesi_tot += np.abs(w); n_pesi += 1
        elif modello == "b":
            d = ic[gs]
            d = d[np.isfinite(d).all(1)]
            mu, sd, n = d.mean(0), d.std(0, ddof=1), len(d)
            t = np.where(sd > 0, mu / (sd / np.sqrt(n)), 0.0)
            sel = np.abs(t) > SOGLIA_T
            w = np.where(sel, np.sign(mu), 0.0) / max(1, sel.sum())
            b0 = 0.0
            if sel.sum() == 0:
                continue
            pesi_tot += np.abs(w); n_pesi += 1
        else:
            from sklearn.ensemble import HistGradientBoostingRegressor
            Xt = np.concatenate([X[s][righe[s]] for s in gs])
            yt = np.concatenate([y[s][righe[s]] for s in gs])
            mod = HistGradientBoostingRegressor(max_iter=200, max_depth=3, learning_rate=0.05, random_state=SEME, early_stopping=False)
            mod.fit(Xt, yt)
        for t_ in range(R, fine):
            m = ok[t_]
            if not m.any():
                continue
            if modello == "c":
                out[t_, m] = mod.predict(X[t_][m])
            else:
                out[t_, m] = X[t_][m].astype(float) @ w + b0
        if log:
            log(f"{modello} {pann.date[R].date()} giorni {len(gs)}")
    return out, (pesi_tot / n_pesi if n_pesi else pesi_tot)


# ---------------------------------------------------------------------------------------------------- portafoglio
def pesi_portafoglio(score: np.ndarray, pann: fb.Pannello, settore: np.ndarray, banda: bool):
    """W (T x N): pesi con segno, metà capitale per lato, pesi per rischio (1/dev. std. su 63 giorni fino a t), neutrale per settore.
    banda=False: ribilancio ogni giorno verso il 10% piu' alto/basso. banda=True: si tiene finché si resta nel 20%, si entra solo nel 10%."""
    T, N = score.shape
    r = pann.r()
    sd = pd.DataFrame(r).rolling(FINESTRA_RISCHIO, min_periods=FINESTRA_RISCHIO).std().to_numpy()
    perm = np.random.default_rng(SEME).permutation(N)
    ordine_casuale = np.empty(N, int); ordine_casuale[perm] = np.arange(N)
    elig = pann.ammessi & np.isfinite(score) & np.isfinite(pann.C) & np.isfinite(sd) & (sd > 0)
    W = np.zeros((T, N))
    in_lungo, in_corto = np.zeros(N, bool), np.zeros(N, bool)
    G = int(settore.max()) + 1
    for t in range(T):
        idx = np.flatnonzero(elig[t])
        n = len(idx)
        if n < fb.MIN_AMMESSI:
            in_lungo[:] = False; in_corto[:] = False
            continue
        idx = idx[np.argsort(ordine_casuale[idx], kind="stable")]
        o = np.argsort(score[t, idx], kind="stable")       # dal piu' basso al piu' alto
        sidx = idx[o]
        k = max(1, int(np.floor(QUOTA * n)))
        m = max(k, int(np.floor(BANDA * n)))
        L = np.zeros(N, bool); S = np.zeros(N, bool)
        if banda:
            L[sidx[n - m:]] = in_lungo[sidx[n - m:]]
            S[sidx[:m]] = in_corto[sidx[:m]]
        L[sidx[n - k:]] = True
        S[sidx[:k]] = True
        in_lungo, in_corto = L.copy(), S.copy()
        w = 1.0 / sd[t]
        wl, ws = np.where(L, w, 0.0), np.where(S, w, 0.0)
        wl, ws = wl / wl.sum() * 0.5, ws / ws.sum() * 0.5
        gl, gs_ = np.bincount(settore, wl, G), np.bincount(settore, ws, G)
        minimo = np.minimum(gl, gs_)
        fl = np.where(gl > 0, minimo / np.where(gl > 0, gl, 1), 0.0)
        fs = np.where(gs_ > 0, minimo / np.where(gs_ > 0, gs_, 1), 0.0)
        wl, ws = wl * fl[settore], ws * fs[settore]
        if wl.sum() <= 0 or ws.sum() <= 0:
            continue
        W[t] = wl / wl.sum() * 0.5 - ws / ws.sum() * 0.5
    return W


def simula_pesi(W: np.ndarray, pann: fb.Pannello) -> dict:
    prima = np.flatnonzero(np.abs(W).sum(1) > 0)
    if len(prima) == 0:
        raise RuntimeError("nessun giorno con posizioni")
    P = np.where(W != 0, W / np.where(np.isfinite(pann.C), pann.C, 1.0), 0.0)
    return fb.simula(P, 1, pann, int(prima[0]))
