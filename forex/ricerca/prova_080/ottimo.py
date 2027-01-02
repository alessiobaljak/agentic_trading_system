"""Prova 080: quote di ogni giorno che rendono di più con le spese, il rischio e il tetto di leva: max a'w - costi - avversione/2 * w'Cw, |w| totale <= tetto. Discesa per coordinate."""
import numpy as np
from numba import njit


@njit(cache=True)
def _cerca(a, cl, cv, C, av, pen, w, giri):
    n = len(a)
    for _ in range(giri):
        mx = 0.0
        for j in range(n):
            if not (C[j, j] > 0): continue
            g = a[j]
            for k in range(n): g -= av * C[j, k] * w[k]
            g += av * C[j, j] * w[j]; d = av * C[j, j]; x = 0.0
            if g > cl[j] + pen: x = (g - cl[j] - pen) / d
            elif g < -(cv[j] + pen): x = (g + cv[j] + pen) / d
            mx = max(mx, abs(x - w[j])); w[j] = x
        if mx < 1e-5: break
    return w


@njit(cache=True)
def quote(a, cl, cv, C, av, tetto, giri=300):
    """a: guadagno atteso di chi compra; cl, cv: costo di chi compra e di chi vende; C: covarianza; tetto: somma massima delle posizioni."""
    w = _cerca(a, cl, cv, C, av, 0.0, np.zeros(len(a)), giri)
    if np.abs(w).sum() <= tetto: return w
    lo, hi = 0.0, np.abs(a).max()
    for _ in range(25):
        m = (lo + hi) / 2; w = _cerca(a, cl, cv, C, av, m, w, giri)
        if np.abs(w).sum() > tetto: lo = m
        else: hi = m
    return _cerca(a, cl, cv, C, av, hi, w, giri)


def covarianze(Y, n=120, stringi=0.1, sposta=1):
    """Covarianza mobile (n giorni, media zero) dei rendimenti Y giorni x coppie, nota `sposta` giorni dopo; fuori diagonale ristretta."""
    Y = np.clip(np.nan_to_num(Y), -.05, .05); T, k = Y.shape; out = np.zeros((T, k, k)); S = np.zeros((k, k)); 
    for t in range(T):
        i = t - sposta
        if i >= 0: S += np.outer(Y[i], Y[i])
        if i - n >= 0: S -= np.outer(Y[i - n], Y[i - n])
        m = min(i + 1, n)
        if m >= 60: C = S / m; out[t] = C * (1 - stringi) + np.diag(np.diag(C)) * stringi
    return out


@njit(cache=True)
def _cerca2(a, cl, cv, C, av, pen, w, w0, giri):
    """Come _cerca, partendo da posizioni gia aperte w0: chiudere non costa di piu, aprire costa un giro intero."""
    n = len(a); g = np.empty(n)
    for j in range(n):
        s = 0.0
        for k in range(n): s += C[j, k] * w[k]
        g[j] = a[j] - av * s
    for _ in range(giri):
        mx = 0.0
        for j in range(n):
            d = av * C[j, j]
            if not (d > 0): continue
            h = g[j] + d * w[j]; lo, hi = min(0.0, w0[j]), max(0.0, w0[j])
            x = (h - pen) / d if h > pen else (h + pen) / d if h < -pen else 0.0
            if x > hi: x = max(hi, (h - cl[j] - pen) / d)
            elif x < lo: x = min(lo, (h + cv[j] + pen) / d)
            dx = x - w[j]
            if dx != 0.0:
                for k in range(n): g[k] -= av * C[j, k] * dx
                w[j] = x; mx = max(mx, abs(dx))
        if mx < 1e-4: break
    return w


@njit(cache=True)
def quote2(a, cl, cv, C, av, tetto, w0, giri=200):
    w = _cerca2(a, cl, cv, C, av, 0.0, w0.copy(), w0, giri)
    if np.abs(w).sum() <= tetto: return w
    lo, hi = 0.0, np.abs(a).max() * 2
    for _ in range(18):
        m = (lo + hi) / 2; w = _cerca2(a, cl, cv, C, av, m, w, w0, giri)
        if np.abs(w).sum() > tetto: lo = m
        else: hi = m
    return _cerca2(a, cl, cv, C, av, hi, w, w0, giri)


@njit(cache=True)
def stadi(alfe, prezzi, D, sc, nl, nv, C, av, tetto, usa):
    """alfe: stadi x giorni x coppie; prezzi, D, sc: (stadi+1) x giorni x coppie (l'ultimo è l'uscita). Torna lordo, costi, notti per giorno, leva massima e posizioni."""
    S, T, n = alfe.shape; lo = np.zeros(T); co = np.zeros(T); nt = np.zeros(T); lev = np.zeros(T); W = np.zeros((S, T, n))
    for t in range(T):
        if not usa[t]: continue
        ok = np.ones(n, np.bool_)
        for j in range(n):
            for s in range(S + 1):
                if not (np.isfinite(prezzi[s, t, j]) and np.isfinite(D[s, t, j])): ok[j] = False
            if not (C[t, j, j] > 0) or not np.isfinite(nl[t, j]): ok[j] = False
        K = np.where(ok)[0]; m = len(K)
        if m < 5: continue
        c = np.empty((m, m))
        for i in range(m):
            for k in range(m): c[i, k] = C[t, K[i], K[k]]
        w = np.zeros(m)
        for s in range(S):
            a = np.empty(m); cl = np.empty(m); cv = np.empty(m)
            for i in range(m):
                j = K[i]; a[i] = alfe[s, t, j] if np.isfinite(alfe[s, t, j]) else 0.0; k = sc[s, t, j] + sc[S, t, j]
                cl[i] = D[s, t, j] + k - nl[t, j]; cv[i] = D[S, t, j] + k - nv[t, j]
            w1 = quote2(a, cl, cv, c, av, tetto, w)
            for i in range(m):
                j = K[i]; d = w1[i] - w[i]
                if d != 0: co[t] += abs(d) * sc[s, t, j] + max(d, 0.0) * D[s, t, j]
                lo[t] += w1[i] * (prezzi[s + 1, t, j] - prezzi[s, t, j]) / prezzi[0, t, j]; W[s, t, j] = w1[i]
            w = w1; lev[t] = max(lev[t], np.abs(w).sum())
        for i in range(m):
            j = K[i]; co[t] += abs(w[i]) * sc[S, t, j] + max(-w[i], 0.0) * D[S, t, j]; nt[t] += w[i] * nl[t, j] if w[i] > 0 else -w[i] * nv[t, j]
    return lo, co, nt, lev, W
