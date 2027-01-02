"""Prova 365: quanto costa un nodo di formula, con numeri a caso (nessun dato di mercato)."""
import time
import numpy as np
import numba as nb


@nb.njit(cache=False)
def media(x, w):
    T, N = x.shape
    out = np.empty((T, N), np.float32)
    for i in range(N):
        s = 0.0
        for t in range(T):
            s += x[t, i]
            if t >= w:
                s -= x[t - w, i]
            out[t, i] = s / w if t >= w - 1 else np.nan
    return out


@nb.njit(cache=False)
def rango(x, w):
    T, N = x.shape
    out = np.empty((T, N), np.float32)
    for t in range(T):
        for i in range(N):
            c = 0
            for k in range(max(0, t - w + 1), t + 1):
                c += x[k, i] <= x[t, i]
            out[t, i] = c / w
    return out


@nb.njit(cache=False)
def correla(x, y, w):
    T, N = x.shape
    out = np.empty((T, N), np.float32)
    for i in range(N):
        a = b = aa = bb = ab = 0.0
        for t in range(T):
            u, v = x[t, i], y[t, i]
            a += u; b += v; aa += u * u; bb += v * v; ab += u * v
            if t >= w:
                u, v = x[t - w, i], y[t - w, i]
                a -= u; b -= v; aa -= u * u; bb -= v * v; ab -= u * v
            d = (aa - a * a / w) * (bb - b * b / w)
            out[t, i] = (ab - a * b / w) / np.sqrt(d) if d > 1e-20 and t >= w - 1 else np.nan
    return out


@nb.njit(cache=False)
def valuta(f, r):
    """posizione (scarto normale a 252 giorni), cinque quote, guadagno giornaliero: la parte fissa di ogni formula."""
    m = media(f, 252)
    q = media(f * f, 252)
    T, N = f.shape
    p = np.zeros((T, N), np.float32)
    for t in range(T):
        for i in range(N):
            v = q[t, i] - m[t, i] * m[t, i]
            if v > 1e-12:
                p[t, i] = min(3.0, max(-3.0, (f[t, i] - m[t, i]) / np.sqrt(v)))
    h = media(p, 5)
    out = np.zeros(T)
    for t in range(1, T):
        s = 0.0
        for i in range(N):
            a = h[t, i]
            if a == a:
                s += a * r[t, i]
        out[t] = s / N
    return out


def cassa_csrank(x):
    return np.argsort(np.argsort(x, axis=1), axis=1).astype(np.float32) / x.shape[1]


rng = np.random.default_rng(1)
for nome, T, N in (("fondi", 5500, 60), ("azioni", 2250, 900)):
    x = rng.standard_normal((T, N)).astype(np.float32); y = rng.standard_normal((T, N)).astype(np.float32)
    for f, a in ((media, (x, 20)), (rango, (x, 60)), (correla, (x, y, 20)), (valuta, (x, y))):
        f(*a)
        t0 = time.perf_counter()
        for _ in range(20):
            f(*a)
        print(nome, f.__name__, round((time.perf_counter() - t0) / 20 * 1000, 2), "ms")
    t0 = time.perf_counter()
    for _ in range(5):
        cassa_csrank(x)
    print(nome, "rango_fra_titoli", round((time.perf_counter() - t0) / 5 * 1000, 2), "ms")
