"""Prova 383: ricerca nei dati, dalle ore ai giorni (`research/programma7/TRECENTOTTANTATREESIMA.md`).

Dove si muovono i soldi: fra una moneta e l'altra, nelle ore dopo che il perpetuo si e' staccato dal prezzo a pronti, dopo i regolamenti del funding e dopo gli strappi.
Il programma fa tutto da solo: carica, calcola i segnali, allena i modelli solo col passato, sceglie le monete ogni ora e tiene il conto.

    python3 -m research.programma7.trecentottantatreesima ricerca          # 2021-2022, con research/src/anni_di_ricerca.py
    python3 -m research.programma7.trecentottantatreesima tutto            # 2021-2024, con research/src/lettori.py (solo chi giudica)
"""
from __future__ import annotations

import json
import os
import sys
import time
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numba as nb
import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter1d

warnings.filterwarnings("ignore")
QUANTE = 150                       # monete dell'universo: le piu' scambiate nei 30 giorni chiusi prima
SEME = 383
PRIMO_MODELLO = "2020-07-01"       # da qui ci sono previsioni (prima servono solo ad allenare)
STIME = ("ore", "funding", "premio")


def giorno(s: str) -> int:
    return int((np.datetime64(s) - np.datetime64("1970-01-01")).astype(int))


# ------------------------------------------------------------------ dati
def carica(anni: str) -> dict:
    """anni = «ricerca» (fino al 31 dicembre 2022) o «tutto» (fino al 31 dicembre 2024): cambia solo chi legge i dati."""
    if anni == "ricerca":
        from research.src import anni_di_ricerca as fonte
    elif anni == "tutto":
        from research.src import lettori as fonte
    else:
        raise ValueError(anni)
    from research.src.lettori import DatoMancante
    p = fonte.giornaliere(); nomi, t0 = list(p["simboli"]), int(p["t0"]); G_, N = p["close"].shape; H = G_ * 24
    o = np.full((4, H, N), np.nan, np.float32); fu = np.zeros((H + 1, N), np.float32); reg = np.zeros((H + 1, N), bool); mancano = []
    for j, s in enumerate(nomi):
        try:
            d = fonte.ore(s); i = d.index.to_numpy() - t0 * 24; m = (i >= 0) & (i < H)
            o[:, i[m], j] = d[["open", "high", "low", "close"]].to_numpy(np.float32)[m].T
        except DatoMancante:
            mancano.append(("ore", s))
        try:
            d = fonte.funding(s); i = np.rint(d["ts"].to_numpy() / 3_600_000).astype(int) - t0 * 24; m = (i >= 0) & (i <= H)
            np.add.at(fu[:, j], i[m], d["tasso"].to_numpy(np.float32)[m]); reg[i[m], j] = True
        except DatoMancante:
            mancano.append(("funding", s))
    vivo = np.repeat(np.isfinite(p["quote_volume"]) & (p["quote_volume"] > 0), 24, 0)
    o[:, ~vivo] = np.nan                                              # giorno a volume zero: nessuna candela
    return dict(nomi=nomi, t0=t0, G=G_, H=H, N=N, op=o[0], hi=o[1], lo=o[2], cl=o[3], fu=fu, reg=reg, pr=fonte.premio_orario(p).astype(np.float32),
                qv=p["quote_volume"].astype(float), tb=p["taker_buy_quote_volume"].astype(float), dc=p["close"].astype(float), vs=np.asarray(fonte.volume_a_pronti(p), float),
                mancano=mancano)


def universo(d: dict, quante: int = QUANTE) -> np.ndarray:
    """Giorni x quante: gli indici delle monete ammesse quel giorno (con i 30 giorni chiusi prima), in ordine di colonna; -1 dove non ce ne sono."""
    U = np.full((d["G"], quante), -1, np.int32); ok_ = np.isfinite(d["qv"]) & (d["qv"] > 0) & np.isfinite(d["dc"])
    for g in range(30, d["G"]):
        ok = ok_[g - 30:g].all(0); m = np.where(ok, np.median(np.nan_to_num(d["qv"][g - 30:g]), 0), -1.0)
        i = np.argsort(-m, kind="stable")[:quante]; i = np.sort(i[m[i] > 0]); U[g, :len(i)] = i
    return U


# ------------------------------------------------------------------ segnali: riga t = quello che si sa all'apertura dell'ora t
def _sposta(x, k):
    y = np.full_like(x, np.nan)
    y[k:] = x[:-k] if k else x
    return y


def _somma(x, n):
    c = np.cumsum(np.nan_to_num(x), 0, dtype=np.float64); y = np.full(x.shape, np.nan); y[n:] = c[n:] - c[:-n]; y[n - 1] = c[n - 1]
    return y


def _media(x, n, q=1.0):
    k = _somma(np.isfinite(x).astype(np.float64), n)
    return np.where(k >= n * q, _somma(x, n) / np.maximum(k, 1), np.nan)


def _scarto(x, n, q=1.0):
    m = _media(x, n, q)
    return np.sqrt(np.maximum(_media(x * x, n, q) - m * m, 0))


def _massimo(x, n, q=.95):
    k = _somma(np.isfinite(x).astype(np.float64), n)
    y = maximum_filter1d(np.where(np.isfinite(x), x, -np.inf), n, axis=0, origin=(n - 1) // 2 if n % 2 else n // 2 - 1, mode="constant", cval=-np.inf)
    return np.where((k >= max(1, int(n * q))) & np.isfinite(y), y, np.nan)


def _riporta(x):
    i = np.where(np.isfinite(x), np.arange(len(x))[:, None], 0); np.maximum.accumulate(i, 0, out=i)
    return np.take_along_axis(x, i, 0)


def _rango(x):
    n = np.isfinite(x).sum(1)
    return ((pd.DataFrame(x).rank(axis=1).to_numpy() - .5) / np.maximum(n, 1)[:, None] - .5).astype(np.float32)


def segnali(d: dict, U: np.ndarray, righe: np.ndarray):
    """Genera (nome, righe x monete dell'universo), uno alla volta per non riempire la memoria."""
    H, N = d["H"], d["N"]; g = righe // 24; idx = U[g]; fuori = idx < 0; I = np.where(fuori, 0, idx); R = righe[:, None]

    def c(x):                                                         # da ore x monete a righe x universo
        y = x[R, I].astype(np.float32); y[fuori] = np.nan; y[~np.isfinite(y)] = np.nan
        return y

    def cg(x):                                                        # un dato del giorno: si usa quello del giorno prima
        y = x[g[:, None] - 1, I].astype(np.float32); y[fuori] = np.nan; y[~np.isfinite(y)] = np.nan
        return y

    lc = np.log(d["cl"].astype(np.float64)); lh = np.log(d["hi"].astype(np.float64)); ll = np.log(d["lo"].astype(np.float64)); lo_ = np.log(d["op"].astype(np.float64))
    r1 = np.diff(lc, axis=0, prepend=np.full((1, N), np.nan))
    M = np.zeros((d["G"], N), bool); a, b = np.nonzero(U >= 0); M[a, U[a, b]] = True; M = np.repeat(M, 24, 0)
    mk = np.nanmean(np.where(M, r1, np.nan), 1)
    iB = d["nomi"].index("BTCUSDT"); out = {}
    for n in (1, 2, 4, 8, 12, 24, 48, 72, 168, 336, 720):
        out[f"r{n}"] = c(_sposta(lc - _sposta(lc, n), 1))
    for n, q in ((24, 1.0), (168, .95), (720, .95)):
        out[f"vol{n}"] = c(_sposta(_scarto(r1, n, q), 1))
    mm = np.where(np.isfinite(r1), mk[:, None], np.nan); a1, a2 = _media(r1, 720, .95), _media(mm, 720, .95)
    beta = _sposta((_media(r1 * mm, 720, .95) - a1 * a2) / (_media(mm * mm, 720, .95) - a2 * a2), 1); out["beta"] = c(beta)
    res = r1 - beta * mk[:, None]
    for n in (4, 24, 72, 168, 720):
        out[f"res{n}"] = c(_sposta(_somma(res, n), 1))
    out["ivol"] = c(_sposta(_scarto(res, 168, .95), 1))
    a1, a2 = _media(r1, 168, .95), _media(r1 * r1, 168, .95)
    out["skew"] = c(_sposta((_media(r1 ** 3, 168, .95) - 3 * a1 * a2 + 2 * a1 ** 3) / _scarto(r1, 168, .95) ** 3, 1))
    out["max1h"] = c(_sposta(_massimo(r1, 168), 1)); out["min1h"] = c(-_sposta(_massimo(-r1, 168), 1))
    for n in (24, 72, 168, 720):
        a1, a2 = _massimo(lh, n), -_massimo(-ll, n)
        out[f"dhi{n}"], out[f"dlo{n}"], out[f"pos{n}"] = c(_sposta(lc - a1, 1)), c(_sposta(lc - a2, 1)), c(_sposta((lc - a2) / (a1 - a2), 1))
    rng = lh - ll
    out["rng24"] = c(_sposta(_media(rng, 24), 1)); out["rngr"] = out["rng24"] / c(_sposta(_media(rng, 168, .95), 1))
    out["wick"] = c(_sposta(_media((np.minimum(lo_, lc) - ll) - (lh - np.maximum(lo_, lc)), 24), 1))
    out["rng1"] = c(_sposta(rng, 1)) / out["vol168"]; out["cl1"] = c(_sposta((lc - ll) / np.where(rng > 0, rng, np.nan), 1))
    for G_ in (7, 20):                                                # lo stesso blocco di 4 ore nei giorni prima
        e = r1 - mk[:, None]; s = np.vstack([np.zeros((1, N)), np.cumsum(np.nan_to_num(e), 0)]); b4 = np.full((H, N), np.nan); b4[:H - 3] = s[4:H + 1] - s[:H - 3]
        s = np.zeros((H, N))
        for k in range(1, G_ + 1):
            s += np.nan_to_num(_sposta(b4, 24 * k))
        out[f"stag{G_}"] = c(s / G_) / out["vol168"]
    del lh, ll, lo_, rng, res, mm, a1, a2
    P = d["pr"].astype(np.float64)                                    # il premio del perpetuo sul pronti
    out["pr1"] = c(_sposta(P, 1))
    for n in (8, 24, 72, 168, 720):
        out[f"pr{n}"] = c(_sposta(_media(P, n, .9), 1))
    out["dpr"], out["dpr8"] = out["pr1"] - out["pr72"], out["pr8"] - out["pr72"]
    for k in (2, 3, 4):
        out[f"prl{k}"] = c(_sposta(P, k))
    for n in (8, 24, 72):
        out[f"prmax{n}"], out[f"prmin{n}"] = c(_sposta(_massimo(P, n), 1)), c(-_sposta(_massimo(-P, n), 1))
    out["prsd24"], out["prsd168"] = c(_sposta(_scarto(P, 24, .9), 1)), c(_sposta(_scarto(P, 168, .9), 1))
    out["dpr1h"], out["dpr4h"] = out["pr1"] - out["prl2"], out["pr1"] - c(_sposta(P, 5))
    t = np.arange(H); hh = t % 8; ini = np.maximum(np.where(hh == 0, t - 8, t - hh), 0)      # premio medio dall'ultimo regolamento: il funding che sta per arrivare
    s = np.vstack([np.zeros((1, N)), np.cumsum(np.nan_to_num(P), 0)]); k = np.vstack([np.zeros((1, N)), np.cumsum(np.isfinite(P), 0)])
    m = (s[t] - s[ini]) / np.where(k[t] - k[ini] > 0, k[t] - k[ini], np.nan); out["fatt"] = c(m + np.clip(.0001 - m, -.0005, .0005))
    del P, s, k, m
    F = d["fu"][:H].astype(np.float64)                                # il regolamento delle ore t si conosce alle t
    for n in (24, 72, 168, 720):
        out[f"fu{n}"] = c(_somma(F, n))
    out["fu1"] = c(_somma(F, 8))                                      # l'ultimo regolamento; dove sono ogni 4 ore, gli ultimi due insieme
    del F
    qv, lq = d["qv"], np.log(np.where(d["qv"] > 0, d["qv"], np.nan)); q30 = _media(lq, 30)
    out["volu"], out["va1"], out["va3"], out["va7"] = cg(q30), cg(lq - q30), cg(_media(lq, 3) - q30), cg(_media(lq, 7) - q30)
    tr = np.where(qv > 0, d["tb"] / qv - .5, np.nan)
    out["tk1"], out["tk3"], out["tk7"], out["tk30"] = cg(tr), cg(_media(tr, 3)), cg(_media(tr, 7)), cg(_media(tr, 30)); out["dtk"] = out["tk1"] - out["tk30"]
    sp = np.log(np.where((qv > 0) & (d["vs"] > 0), d["vs"] / qv, np.nan)); out["sp1"], out["sp7"], out["dsp"] = cg(sp), cg(_media(sp, 7)), cg(sp - _media(sp, 30, .9))
    out["ill"] = cg(np.log(_media(np.abs(np.diff(np.log(d["dc"]), axis=0, prepend=np.nan)) / qv, 30)))
    out["eta"] = cg(np.log(np.maximum(np.cumsum(np.isfinite(d["dc"]), 0), 1).astype(float)))
    v = out["vol168"]
    for n in (1, 2, 4, 8, 12, 24, 48, 72, 168, 720):
        out[f"z{n}"] = out[f"r{n}"] / v / np.sqrt(n)
    for n in (4, 24, 72, 168):
        out[f"ze{n}"] = out[f"res{n}"] / v / np.sqrt(n)
    for n in (1, 4, 24):
        b_ = _sposta(lc - _sposta(lc, n), 1)[righe, iB][:, None]; out[f"lead{n}"] = (out["beta"] * b_ - out[f"r{n}"]).astype(np.float32)
    out["vr"], out["vr2"] = out["vol24"] / out["vol168"], out["vol168"] / out["vol720"]
    return out


VERI = ("prl2 prl3 prl4 prmax8 prmin8 prmax24 prmin24 prmax72 prmin72 prsd24 prsd168 dpr1h dpr4h fatt z1 z2 z4 z8 z12 z24 z48 z72 z168 z720 ze4 ze24 ze72 ze168 lead1 lead4 lead24 rng1 cl1 rngr "
        "stag7 stag20 vol24 vol168 vol720 beta ivol skew max1h min1h dhi24 dlo24 dhi72 dlo72 dhi168 dlo168 dhi720 dlo720 rng24 wick pr1 pr8 pr24 pr72 pr168 pr720 dpr dpr8 fu1 fu24 fu72 fu168 fu720 "
        "volu va1 va3 va7 tk1 tk3 tk7 tk30 dtk sp1 sp7 dsp ill eta vr vr2").split()
RANGHI = ("r1 r2 r4 r8 r12 r24 r48 r72 r168 r336 r720 vol24 vol168 vol720 beta res4 res24 res72 res168 res720 ivol skew max1h min1h dhi24 dlo24 pos24 dhi72 dlo72 pos72 dhi168 dlo168 pos168 dhi720 dlo720 "
          "pos720 rng24 wick pr1 pr8 pr24 pr72 pr168 pr720 dpr dpr8 fu24 fu72 fu168 fu720 fu1 volu va1 va3 va7 tk1 tk3 tk7 tk30 dtk sp1 sp7 dsp ill eta").split()


def matrice(out: dict) -> np.ndarray:
    """righe x universo x (valori veri + posizioni in classifica)."""
    X = np.empty((*out["r1"].shape, len(VERI) + len(RANGHI)), np.float32)
    for k, n in enumerate(VERI):
        x = out[n].astype(np.float32); x[~np.isfinite(x)] = np.nan; X[..., k] = x
    for k, n in enumerate(RANGHI):
        X[..., len(VERI) + k] = _rango(out[n])
    return X


# ------------------------------------------------------------------ modelli
def bersaglio(d, U, righe, vol, h):
    """Rendimento delle h ore dopo, funding compreso, meno il mercato, in unita' di volatilita' della moneta."""
    H = d["H"]; op = _riporta(d["op"]); cf = np.cumsum(d["fu"][:H].astype(np.float64), 0); idx = U[righe // 24]; I = np.where(idx < 0, 0, idx); ok = righe + h < H
    y = np.full(idx.shape, np.nan); a = righe[ok][:, None]; J = I[ok]
    y[ok] = op[a + h, J].astype(np.float64) / op[a, J] - 1 - (cf[a + h, J] - cf[a, J]); y[(idx < 0) | ~np.isfinite(d["op"][righe[:, None], I])] = np.nan
    w = np.where(np.isfinite(y) & np.isfinite(vol), 1 / vol, 0); m = (np.nan_to_num(y) * w).sum(1) / np.maximum(w.sum(1), 1e-9)
    return np.clip((y - m[:, None]) / vol / np.sqrt(h), -4, 4)


def previsioni(d, U, righe, X, Y, h, ogni_mesi=3, passo=5, seme=SEME, giri=150, finestra=None, mesi_dal=PRIMO_MODELLO):
    """Ogni ``ogni_mesi`` mesi un modello nuovo sul passato, tutto o solo gli ultimi ``finestra`` giorni (una riga ogni ``passo`` ore, solo esiti gia' noti)."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    P = np.full(Y.shape, np.nan, np.float32); t0 = d["t0"]; viva = U[righe // 24] >= 0; ultimo = d["t0"] + d["G"]
    for m in pd.date_range(mesi_dal, "2030-01-01", freq=f"{ogni_mesi}MS"):
        a = (giorno(m.strftime("%Y-%m-%d")) - t0) * 24; b = (giorno((m + pd.DateOffset(months=ogni_mesi)).strftime("%Y-%m-%d")) - t0) * 24
        if a >= (ultimo - t0) * 24:
            break
        tr = np.flatnonzero((righe + h <= a) & (righe % passo == 0) & (righe >= (a - finestra * 24 if finestra else 0))); te = np.flatnonzero((righe >= a) & (righe < b)); Q = np.isfinite(Y[tr])
        g = HistGradientBoostingRegressor(max_iter=giri, learning_rate=.05, max_leaf_nodes=16, min_samples_leaf=1000, l2_regularization=50, max_features=.3, early_stopping=False, random_state=seme)
        g.fit(X[tr][Q], Y[tr][Q])
        for z in np.array_split(te, max(1, len(te) // 500)):
            V = viva[z]; o = np.full(V.shape, np.nan, np.float32)
            if V.any():
                o[V] = g.predict(X[z][V])
            P[z] = o
    return P


def _centra(x):
    return x - np.nanmean(x, 1, keepdims=True)


# ------------------------------------------------------------------ il conto
@nb.njit(cache=True)
def conto(A, PE, MX, VO, BE, LE, idx, righe, op, hi, lo, cl, fu, scarto, passo, minimo, capitale, per_lato, vantaggio, neutro, fascia, stop, attesa, ogni, comm, ritardo, pot, tetto, tr_out):
    """A ogni decisione: le ``per_lato`` monete con piu' guadagno atteso comprate e quelle con meno vendute; chi e' gia' dentro ha ``vantaggio`` in piu' (le spese risparmiate).
    Pesi inversi alla volatilita', meta' del valore per lato, tutto a mercato all'apertura. Stop solo sulle vendite, sul prezzo dell'ultima decisione."""
    H, N = op.shape; K, C = A.shape; q = np.zeros(N); cassa = capitale; ult = np.full(N, np.nan); rif = np.full(N, np.nan); ferma = np.zeros(N)
    eq = np.empty(H); wo = np.empty(H); es = np.zeros(H); sp = np.zeros(H); fn = np.zeros(H); ct = np.zeros(8); k = 0; w = np.zeros(N); morto = False; ntr = 0; lati = np.zeros(N, np.int8)
    for t in range(H):
        for j in range(N):
            if q[j] != 0:
                if fu[t, j] != 0:
                    x = q[j] * (op[t, j] if np.isfinite(op[t, j]) else ult[j]) * fu[t, j]; cassa -= x; fn[t] -= x
        while k < K and righe[k] + ritardo < t:
            k += 1
        if k < K and righe[k] + ritardo == t and righe[k] % ogni == 0 and not morto:
            e = cassa; n = 0
            for j in range(N):
                if q[j] != 0:
                    e += q[j] * (op[t, j] if np.isfinite(op[t, j]) else ult[j])
            s = np.full(C, -1e9); z = np.full(C, -1e9)
            for c in range(C):
                j = idx[k, c]
                if j < 0 or not np.isfinite(A[k, c]) or not np.isfinite(op[t, j]) or not np.isfinite(VO[k, c]):
                    continue
                n += 1; s[c] = A[k, c] + (vantaggio if q[j] > 0 else -PE[k, c]); z[c] = -A[k, c] + (vantaggio if q[j] < 0 else -PE[k, c])
                if ferma[j] > t:
                    z[c] = -1e9
            w[:] = 0.0
            if n >= 15:
                m = min(per_lato, n // 3); L = np.argsort(-s, kind="mergesort")[:m]
                for c in L:
                    z[c] = -1e9
                V = np.argsort(-z, kind="mergesort")[:m]
                bl = bv = nl = nv = 0.0                                # quanto ogni lato segue il mercato
                for c in L:
                    if s[c] > -1e8:
                        x = 1 / max(VO[k, c], .003) ** pot; nl += x; bl += x * BE[k, c]
                for c in V:
                    if z[c] > -1e8:
                        x = 1 / max(VO[k, c], .003) ** pot; nv += x; bv += x * BE[k, c]
                bl = max(bl / max(nl, 1e-12), .3); bv = max(bv / max(nv, 1e-12), .3); ql = .5 + neutro * (bv / (bl + bv) - .5)
                for S, sg, pt in ((L, 1.0, s), (V, -1.0, z)):
                    tot = 0.0; lato = LE[k] * (ql if sg > 0 else 1 - ql)
                    for c in S:
                        if pt[c] > -1e8:
                            tot += 1 / max(VO[k, c], .003) ** pot
                    for c in S:
                        if pt[c] > -1e8:
                            w[idx[k, c]] = sg * min(min(1 / max(VO[k, c], .003) ** pot / tot, tetto) * lato, MX[k, c] / e)
            for giro in range(2):                                     # prima uscite e riduzioni, poi aperture
                for j in range(N):
                    if not np.isfinite(op[t, j]):
                        continue
                    p = op[t, j]
                    if giro == 0:
                        rif[j] = p
                    if w[j] == 0 and q[j] == 0:
                        continue
                    cur = q[j] * p / e; nq = w[j] * e / p
                    if w[j] * q[j] > 0 and abs(w[j] - cur) < fascia:
                        continue
                    if passo[j] > 0:
                        nq = np.sign(nq) * np.floor(round(abs(nq) / passo[j], 9)) * passo[j]
                    if giro == 0:                                     # chiude del tutto, o riduce
                        if q[j] == 0:
                            continue
                        if w[j] == 0 or nq * q[j] <= 0:
                            dq = -q[j]
                        elif abs(nq) < abs(q[j]):
                            dq = nq - q[j]
                        else:
                            continue
                        if dq != -q[j] and abs(dq * p) < minimo[j]:
                            ct[3] += 1; continue
                    else:
                        if nq == 0 and w[j] != 0 and q[j] == 0:
                            ct[3] += 1; continue
                        if nq * q[j] < 0 or abs(nq) <= abs(q[j]):
                            continue
                        dq = nq - q[j]
                        if abs(dq * p) < minimo[j]:
                            ct[3] += 1; continue
                    px = p * (1 + scarto[t // 720, j] * np.sign(dq)); v = abs(dq) * px; cassa -= dq * px + v * comm; sp[t] += v * comm + abs(dq) * p * scarto[t // 720, j]; ct[0] += v; ct[1] += 1
                    if ntr < len(tr_out):
                        tr_out[ntr, 0] = t; tr_out[ntr, 1] = j; tr_out[ntr, 2] = dq; tr_out[ntr, 3] = px; tr_out[ntr, 4] = v * comm; tr_out[ntr, 5] = e; ntr += 1
                    q[j] += dq
                    if abs(q[j]) * p < 1e-6:
                        q[j] = 0.0
        g = 0.0; e = cassa; b = cassa
        for j in range(N):
            if q[j] == 0:
                if np.isfinite(cl[t, j]):
                    ult[j] = cl[t, j]
                continue
            fine = False; px = 0.0
            if np.isfinite(op[t, j]):
                if stop > 0 and q[j] < 0 and hi[t, j] >= rif[j] * (1 + stop):
                    px = max(rif[j] * (1 + stop), op[t, j]) * (1 + scarto[t // 720, j]); fine = True; ferma[j] = t + attesa; ct[2] += 1
                ult[j] = cl[t, j]
            else:                                                     # senza candele: se non torna piu' si chiude all'ultima chiusura
                fine = True
                for u in range(t, H):
                    if np.isfinite(op[u, j]):
                        fine = False; break
                if fine:
                    px = ult[j] * (1 - scarto[t // 720, j] * np.sign(q[j])); ct[4] += 1
            if fine:
                v = abs(q[j]) * px; cassa += q[j] * px - v * comm; sp[t] += v * comm + v * scarto[t // 720, j]; ct[0] += v; ct[1] += 1; e += q[j] * px - v * comm; b += q[j] * px - v * comm
                if ntr < len(tr_out):
                    tr_out[ntr, 0] = t; tr_out[ntr, 1] = j; tr_out[ntr, 2] = -q[j]; tr_out[ntr, 3] = px; tr_out[ntr, 4] = v * comm; tr_out[ntr, 5] = e; ntr += 1
                q[j] = 0.0
                continue
            e += q[j] * ult[j]; g += abs(q[j] * ult[j]); b += q[j] * ((lo[t, j] if q[j] > 0 else hi[t, j]) if np.isfinite(lo[t, j]) else ult[j])
        eq[t] = e; wo[t] = b; es[t] = g / e if e > 0 else 0.0
        if e <= 0 and not morto:
            morto = True; q[:] = 0.0; cassa = 0.0; ct[5] = t
    ct[6] = ntr
    return eq, wo, es, sp, fn, ct


@nb.njit(cache=True)
def _operazioni(tr, n, op, fu):
    """Dagli ordini alle operazioni: una moneta su un lato dall'apertura alla chiusura o al cambio di lato, netta di spese e funding.
    Colonne: ora d'entrata, ora d'uscita, moneta, lato, guadagno, valore medio entrato, commissioni, funding, conto all'entrata."""
    N = op.shape[1]; H = op.shape[0]; q = np.zeros(N); r = np.zeros((N, 9)); out = np.empty((n + N, 9)); k = 0; ult = np.zeros(N, np.int64)
    fa = np.zeros(N)
    for i in range(n + 1):
        t = int(tr[i, 0]) if i < n else H - 1; j0 = int(tr[i, 1]) if i < n else -1
        for j in (range(j0, j0 + 1) if i < n else range(N)):
            if q[j] != 0:
                for u in range(ult[j] + 1, t + 1):
                    if fu[u, j] != 0 and np.isfinite(op[u, j]):
                        x = -q[j] * op[u, j] * fu[u, j]; r[j, 4] += x; r[j, 7] += x
            ult[j] = t
        if i == n:
            break
        dq, px, c, e = tr[i, 2], tr[i, 3], tr[i, 4], tr[i, 5]; j = j0
        if q[j] == 0:
            r[j] = 0.0; r[j, 0] = t; r[j, 2] = j; r[j, 3] = np.sign(dq); r[j, 8] = e
        if q[j] * dq >= 0:
            r[j, 5] += abs(dq) * px
        r[j, 4] -= dq * px + c; r[j, 6] += c; q[j] += dq
        if abs(q[j]) * px < 1e-6:
            q[j] = 0.0; r[j, 1] = t; out[k] = r[j]; k += 1
    for j in range(N):
        if q[j] != 0:
            u = H - 1
            while u > 0 and not np.isfinite(op[u, j]):
                u -= 1
            r[j, 4] += q[j] * op[u, j]; r[j, 1] = H; out[k] = r[j]; k += 1
    return out[:k]


# ------------------------------------------------------------------ le ricette
# orizzonti: ore del modello -> peso; per_lato: monete comprate e vendute; vantaggio: quanto deve valere di piu' chi entra rispetto a chi e' gia' dentro
_CONTO = dict(pena=4.0, calma=.015, neutro=1.0, fascia=.02, stop=.30, attesa=24, pot=1.0, tetto=.12)
RICETTE = {
    "A": dict(_CONTO, tipo="modelli", orizzonti={8: 1.5, 24: .5}, semi=(383, 1), per_lato=12, vantaggio=.005, leva=3.0, ogni=1),
    "B": dict(_CONTO, tipo="modelli", orizzonti={8: 1.5, 24: .5}, semi=(383, 1), per_lato=15, vantaggio=.005, leva=2.5, ogni=4),
    "C": dict(_CONTO, tipo="formula", pesi={"pr24": -1.0, "pr1": -.3, "r8": -.3, "fu1": -.3, "ill": .3}, gobba=1.0, scala=.3, per_lato=20, vantaggio=.006, leva=3.0, ogni=4),
}


def _minimi(nomi):
    import pathlib
    fl = json.loads((pathlib.Path(__file__).resolve().parents[1] / "src" / "minimi_binance.json").read_text())["filtri"]; b = [n.partition("_prima_del_")[0] for n in nomi]
    return np.array([float(fl[n]["passo"]) if n in fl else 0.0 for n in b]), np.array([float(fl[n]["valore_minimo"]) if n in fl else 5.0 for n in b])


def guadagno_atteso(r: dict, P: dict, vol: np.ndarray) -> np.ndarray:
    """Somma dei guadagni attesi dei modelli, in frazione del prezzo: previsione (in unita' di volatilita') x volatilita' x radice delle ore."""
    A = 0.0
    for h, peso in r["orizzonti"].items():
        A = A + peso * np.mean([_centra(P[h, s].astype(np.float64)) for s in r["semi"]], 0) * vol * np.sqrt(h)
    return A


def formula(r, out, vol):
    """Ricetta senza modelli: somma pesata delle posizioni in classifica (da -0,5 a 0,5), in unita' di volatilita'. La «gobba» premia chi nelle ultime 24 ore si e' mosso come le altre e punisce i due estremi."""
    s = sum(p * np.nan_to_num(_rango(out[k])) for k, p in r["pesi"].items()) + r["gobba"] * (.25 - np.abs(np.nan_to_num(_rango(out["z24"]))))
    return np.where(np.isfinite(out["pr24"]) & np.isfinite(vol), s, np.nan) * vol * np.sqrt(24) * r["scala"]


def scatti(d) -> np.ndarray:
    """Blocchi di 30 giorni x monete: lo scatto minimo di prezzo diviso il prezzo, stimato dai prezzi del blocco **prima** (dal vivo lo dice Binance). Zero se non si capisce."""
    B, N = d["H"] // 720 + 1, d["N"]; R = np.zeros((B, N))
    for b in range(1, B):
        for j in range(N):
            x = np.concatenate([d[k][(b - 1) * 720:b * 720, j] for k in ("op", "hi", "lo", "cl")]).astype(np.float64); x = x[np.isfinite(x)]
            if len(x) < 200:
                continue
            for e in range(2, -9, -1):
                v = x * 10.0 ** -e
                if np.mean(np.abs(v - np.round(v)) < 2 * np.maximum(v * 3e-7, 1e-6)) > .97:
                    R[b, j] = 10.0 ** e / np.median(x); break
    return R


def esegui(d, U, righe, A, out, r, capitale=1000.0, dal="2021-01-01", al=None, scarto_x=1.0, ritardo=0, prezzi=None, minimi=True, comm=.0005, scatto=None, scatto_x=0.0, capienza=0.0):
    """Il conto intero di una ricetta fra due giorni (compresi)."""
    a = (giorno(dal) - d["t0"]) * 24; b = ((giorno(al) - d["t0"] + 1) * 24) if al else d["H"]
    v7, v1 = out["vol168"].astype(np.float64), out["vol24"].astype(np.float64); VO = np.fmax(v7, v1)
    mv = np.nan_to_num(np.nanmedian(v1, 1), nan=.01); LE = r["leva"] * np.minimum(1, r["calma"] / mv)
    BE = np.nan_to_num(out["beta"].astype(np.float64), nan=1.0); k = (righe >= a) & (righe < b); N = d["N"]
    passo, minimo = _minimi(d["nomi"]) if minimi else (np.zeros(N), np.zeros(N))
    sc = np.array([.0001 if n in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else .0002 for n in d["nomi"]]) * scarto_x; TK = scatto if scatto is not None else np.zeros((b // 720 + 1, N)); sc = np.maximum(sc, TK * scatto_x)
    idx = U[righe // 24]; PE = r.get("pena", 0.0) * TK[np.minimum(righe // 720, len(TK) - 1)[:, None], np.where(idx < 0, 0, idx)]
    MX = np.full(idx.shape, np.inf)
    if capienza:                                                      # mai piu' di questa parte del volume di un giorno (mediana dei 30 prima) in una moneta
        qv = np.nan_to_num(d["qv"]); MV = np.stack([np.median(qv[max(0, x - 30):max(x, 1)], 0) for x in range(d["G"])]); MX = capienza * MV[(righe // 24)[:, None], np.where(idx < 0, 0, idx)]
    op = (d["op"] if prezzi is None else prezzi)[:b].astype(np.float64); tr = np.zeros((int(k.sum()) * r["per_lato"] * 4 + 1000, 6))
    eq, wo, es, sp, fn, ct = conto(np.where(np.isfinite(VO), A, np.nan)[k], PE[k], MX[k], VO[k], BE[k], LE[k], idx[k], righe[k], op, d["hi"][:b].astype(np.float64), d["lo"][:b].astype(np.float64), d["cl"][:b].astype(np.float64),
                                   d["fu"][:b].astype(np.float64), sc, passo, minimo, capitale, r["per_lato"], r["vantaggio"], r["neutro"], r["fascia"], r["stop"], r["attesa"], r["ogni"], comm, ritardo, r["pot"], r["tetto"], tr)
    n = int(ct[6]); g0 = a // 24; q = np.maximum(eq[23::24], 1e-12); gg = np.diff(q, prepend=capitale) / np.r_[capitale, q[:-1]]
    # il 31 dicembre dell'ultimo anno si paga l'uscita di quello che e' aperto
    gg[-1] -= es[-1] * (comm + .0002 * scarto_x)
    return dict(eq=eq, wo=wo, es=es, sp=sp, fn=fn, ct=ct, tr=tr[:n], gg=gg[g0:], giorni=np.arange(g0, b // 24) + d["t0"], op=op, a=a, b=b, capitale=capitale, ordini=n)


def settimane(z) -> pd.Series:
    """Le settimane dal lunedi' 4 gennaio 2021 in poi, intere, prodotto dei giorni."""
    s = pd.Series(z["gg"], index=z["giorni"]); lun = [x for x in s.index if (x + 3) % 7 == 0 and x >= 18631 and x + 6 <= s.index[-1]]
    return pd.Series([float(np.prod(1 + s.loc[x:x + 6].to_numpy()) - 1) for x in lun], index=lun)


def _t_robusto(w, L=4):
    if len(w) < 10:
        return float("nan")
    x = np.asarray(w) - np.mean(w); n = len(x); v = (x @ x) / n + 2 * sum((1 - k / (L + 1)) * (x[k:] @ x[:-k]) / n for k in range(1, L + 1))
    return float(np.mean(w) / np.sqrt(v / n))


def misure(z, fu=None) -> dict:
    """Per anno e in tutto: rendimento composto, somma, discesa (fine ora e prezzi peggiori), Sharpe su 365 giorni, spese e funding in % del conto, ordini."""
    g = pd.Series(z["gg"], index=pd.to_datetime(z["giorni"], unit="D")); eq, wo, a = z["eq"], z["wo"], z["a"]; ris = {}
    for nome, s in [(str(y), x) for y, x in g.groupby(g.index.year)] + [("tutto", g)]:
        i = int((s.index[0] - g.index[0]).days) * 24 + a; j = i + len(s) * 24; e = eq[i:j]; pk = np.maximum(np.maximum.accumulate(e), z["capitale"] if i == a else eq[i - 1]); o = z["tr"]; no = int(((o[:, 0] >= i) & (o[:, 0] < j)).sum())
        ris[nome] = dict(composto=float(np.prod(1 + s) - 1), somma=float(s.sum()), discesa=float(1 - (e / pk).min()), discesa_peggiore=float(1 - (wo[i:j] / pk).min()), sharpe=float(s.mean() / s.std() * np.sqrt(365)) if s.std() > 0 else 0.0,
                         spese=float((z["sp"][i:j] / e).sum()), funding=float((z["fn"][i:j] / e).sum()), esposizione=float(z["es"][i:j].mean()), ordini=no, giorno_peggiore=float(s.min()), mesi_positivi=f"{int((s.add(1).groupby(s.index.to_period('M')).prod() > 1).sum())}/{s.index.to_period('M').nunique()}")
    w = settimane(z); ris["tutto"].update(t_robusto=_t_robusto(w), settimane=len(w), settimane_positive=float((w > 0).mean()), saltati_per_minimi=int(z["ct"][3]), stop=int(z["ct"][2]), monete_finite=int(z["ct"][4]), conto_a_zero=bool(z["ct"][5] > 0))
    return ris


def operazioni(z, d) -> pd.DataFrame:
    o = _operazioni(z["tr"], len(z["tr"]), z["op"], d["fu"][:z["b"]].astype(np.float64))
    t = pd.DataFrame(o, columns=["entrata", "uscita", "moneta", "lato", "guadagno", "valore", "commissioni", "funding", "conto"])
    t.insert(0, "giorno", (np.minimum(t["uscita"], z["b"] - 1) // 24 + d["t0"]).astype(int)); t["durata_ore"] = t["uscita"] - t["entrata"]; t["sul_conto"] = t["guadagno"] / t["conto"]; t["moneta"] = [d["nomi"][int(j)] for j in t["moneta"]]
    return t


RESTANO = ("vol168", "vol24", "beta", "r8", "pr24", "pr1", "fu1", "ill", "z24")     # i segnali che servono al conto e alla formula


def prepara(anni, r_usate, cartella, dire=print):
    """Dati, universo, segnali e previsioni per le ricette chieste. ``cartella``: dove appoggiare la matrice dei segnali (alcuni GB)."""
    t = time.time(); d = carica(anni); U = universo(d); righe = np.arange(40 * 24, d["H"]); out = segnali(d, U, righe); dire(f"dati e segnali {time.time() - t:.0f}s; mancano {d['mancano']}")
    servono = sorted({(h, s) for r in r_usate if r["tipo"] == "modelli" for h in r["orizzonti"] for s in r["semi"]}); P = {}
    if servono:
        os.makedirs(cartella, exist_ok=True); dove = {hs: os.path.join(cartella, f"previsioni_{anni}_{hs[0]}_{hs[1]}.npy") for hs in servono}; mancanti = [hs for hs in servono if not os.path.exists(dove[hs])]
    if servono and mancanti:
        f = os.path.join(cartella, "segnali.npy"); X = np.lib.format.open_memmap(f, "w+", np.float32, (*out["r1"].shape, len(VERI) + len(RANGHI)))
        for a in range(0, len(righe), 1000):                          # a blocchi di righe: per colonne il disco non finisce piu'
            X[a:a + 1000] = matrice({n: x[a:a + 1000] for n, x in out.items()})
        X.flush(); del X; X = np.load(f, mmap_mode="r"); out = {k: out[k] for k in RESTANO}; dire(f"matrice dei segnali {time.time() - t:.0f}s")
        for h, s in mancanti:
            np.save(dove[h, s], previsioni(d, U, righe, X, bersaglio(d, U, righe, out["vol168"], h), h, seme=s)); dire(f"modello {h} ore, seme {s}: {time.time() - t:.0f}s")
        del X; os.remove(f)
    P = {hs: np.load(dove[hs]) for hs in servono}
    return d, U, righe, {k: out[k] for k in RESTANO}, P


def voto(serie: dict) -> dict:
    """L'esame in vigore sulle sole serie delle ricette: {nome: settimane}; e lo stesso sulle sole settimane dal 2 gennaio 2023, se ci sono."""
    from research.programma6 import asticella
    ris = {}
    for quando, dal in (("tutto", 18631), ("2023-2024", 19359)):
        w = {k: x[x.index >= dal] for k, x in serie.items()}; w = {k: x for k, x in w.items() if len(x) >= 20}
        if not w:
            continue
        if len(w) == 1:
            w = {**w, **{k + "_bis": x for k, x in w.items()}}
        e = asticella.esame(w, list(w), base=({}, []))["candidate"]; ris[quando] = {k: e[k]["in_vigore"] for k in serie if k in e}
    return ris


def main(anni, cartella, usa=None):
    """Tutte le ricette, dal 1° gennaio 2021 alla fine dei dati. I file della ricerca cominciano con «ricerca_»; quelli di chi giudica hanno i nomi di sempre."""
    from research.src import vault
    usa = usa or list(RICETTE); d, U, righe, out, P = prepara(anni, [RICETTE[k] for k in usa], cartella); TK = scatti(d); ult = np.datetime64(int(d["t0"] + d["G"] - 1), "D"); primi = list(range(2021, int(str(ult)[:4]) + 1))
    dove = os.path.join(os.path.dirname(os.path.abspath(__file__)), "risultati_trecentottantatreesima"); os.makedirs(dove, exist_ok=True); pre = "ricerca_" if anni == "ricerca" else ""; tutto, serie = {}, {}
    vol = out["vol168"].astype(np.float64)
    for k in usa:
        r = RICETTE[k]; A = guadagno_atteso(r, P, vol) if r["tipo"] == "modelli" else formula(r, out, vol); ris = {}
        for nome, kw in {"conto da 1.000": {}, "conto da 10.000": dict(capitale=10000.0), "scarto 0,10%": dict(scarto_x=5.0), "scarto di uno scatto": dict(scatto_x=1.0), "un'ora dopo": dict(ritardo=1), "mai oltre lo 0,5% del volume del giorno": dict(capienza=.005),
                         **{f"conto nuovo nel {y}": dict(dal=f"{y}-01-01", al=f"{y}-12-31") for y in primi}}.items():
            z = esegui(d, U, righe, A, out, r, scatto=TK, **kw); ris[nome] = misure(z); ris[nome]["tutto"]["conto_finale"] = float(z["eq"][-1])
            if not kw:
                w = settimane(z); vault.controlla_serie(w, "settimane"); serie[k] = w; w.rename("netto").rename_axis("settimana").to_csv(os.path.join(dove, f"{pre}settimane_{k}.csv"))
                pd.Series(z["gg"], index=z["giorni"], name="netto").rename_axis("giorno").to_csv(os.path.join(dove, f"{pre}giorni_{k}.csv")); o = operazioni(z, d); o.to_csv(os.path.join(dove, f"{pre}operazioni_{k}.csv.gz"), index=False, float_format="%.6g")
                ris["operazioni"] = {str(y): dict(quante=len(x), vinte=float((x["guadagno"] > 0).mean()), vincita_media=float(x.loc[x["guadagno"] > 0, "sul_conto"].mean()), perdita_media=float(x.loc[x["guadagno"] <= 0, "sul_conto"].mean()), durata_mediana_ore=float(x["durata_ore"].median()), durata_media_ore=float(x["durata_ore"].mean()),
                                                  comprate=float(x.loc[x["lato"] > 0, "sul_conto"].sum()), vendute=float(x.loc[x["lato"] < 0, "sul_conto"].sum()), funding=float((x["funding"] / x["conto"]).sum()), peggiore=float(x["sul_conto"].min())) for y, x in o.groupby(pd.to_datetime(o["giorno"], unit="D").dt.year)}
        tutto[k] = ris; m_ = ris["conto da 1.000"]; print(k, {a: f"{v['composto']:.0%} disc {v['discesa']:.0%}/{v['discesa_peggiore']:.0%} Sh {v['sharpe']:.1f}" for a, v in m_.items()}, "t", round(m_["tutto"]["t_robusto"], 2), flush=True)
        json.dump(tutto, open(os.path.join(dove, f"{pre}misure.json"), "w"), indent=1, ensure_ascii=False)
    tutto["esame"] = voto(serie); json.dump(tutto, open(os.path.join(dove, f"{pre}misure.json"), "w"), indent=1, ensure_ascii=False, default=str); print(tutto["esame"])
    return tutto


if __name__ == "__main__":
    import tempfile
    main(sys.argv[1] if len(sys.argv) > 1 else "ricerca", sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix="trecentottantatreesima_"))
