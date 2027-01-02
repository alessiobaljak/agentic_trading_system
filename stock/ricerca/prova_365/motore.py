"""Prova 365, motore: operazioni (numba), formule, fitness, portafoglio. Tutto cio' che si calcola al giorno t usa solo righe <= t."""
import os
import math
os.environ.setdefault("NUMBA_CACHE_DIR", "/home/user/agentic_trading_system/stock/ricerca/dati/p365/tmp/numba")
import numpy as np
import numba as nb

# ---------------------------------------------------------------- finestre
MEDIA, SOMMA, DEV, Z, ASIM, SOPRA_MEDIA, LEGAME, BETA, PEND = range(9)


@nb.njit(cache=True)
def _agg(s, x, y):
    """s = [n, mx, my, Cxx, Cyy, Cxy, M3x]: aggiunge una coppia (Welford)."""
    n1 = s[0]
    n = n1 + 1.0
    dx = x - s[1]
    dy = y - s[2]
    dn = dx / n
    t1 = dx * dn * n1
    s[1] += dn
    s[2] += dy / n
    s[6] += t1 * dn * (n - 2.0) - 3.0 * dn * s[3]
    s[3] += t1
    s[4] += dy * (y - s[2])
    s[5] += dx * (y - s[2])
    s[0] = n


@nb.njit(cache=True)
def _unisci(a, b, o):
    na, nb_ = a[0], b[0]
    n = na + nb_
    if na == 0:
        o[:] = b
        return
    if nb_ == 0:
        o[:] = a
        return
    dx = b[1] - a[1]
    dy = b[2] - a[2]
    o[6] = a[6] + b[6] + dx * dx * dx * na * nb_ * (na - nb_) / (n * n) + 3.0 * dx * (na * b[3] - nb_ * a[3]) / n
    o[3] = a[3] + b[3] + dx * dx * na * nb_ / n
    o[4] = a[4] + b[4] + dy * dy * na * nb_ / n
    o[5] = a[5] + b[5] + dx * dy * na * nb_ / n
    o[1] = a[1] + dx * nb_ / n
    o[2] = a[2] + dy * nb_ / n
    o[0] = n


@nb.njit(cache=True)
def leggera(x, w, tipo, minimo, eps):
    """come `mobile` per le statistiche di una serie sola (n, media, M2), in variabili semplici: piu' veloce."""
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    Sn = np.zeros(w)
    Sm = np.zeros(w)
    Sq = np.zeros(w)
    for i in range(N):
        col = x[:, i].copy()
        res = np.full(T, np.nan, np.float32)
        for b0 in range(0, T, w):
            fine = min(b0 + w, T)
            n, mu, q = 0.0, 0.0, 0.0
            for t in range(b0, fine):
                u = col[t]
                if u == u:
                    n += 1.0
                    d = u - mu
                    mu += d / n
                    q += d * (u - mu)
                s = t - w + 1
                nn, mm, qq = n, mu, q
                if s > 0 and s % w != 0:
                    k = s % w
                    na = Sn[k]
                    if n == 0:
                        nn, mm, qq = na, Sm[k], Sq[k]
                    elif na > 0:
                        nn = na + n
                        d = mu - Sm[k]
                        qq = Sq[k] + q + d * d * na * n / nn
                        mm = Sm[k] + d * n / nn
                if nn < minimo:
                    continue
                if tipo == MEDIA:
                    res[t] = mm
                elif tipo == SOMMA:
                    res[t] = mm * nn
                elif tipo == DEV:
                    if nn >= 2:
                        res[t] = math.sqrt(max(qq, 0.0) / (nn - 1))
                elif tipo == Z:
                    if nn >= 2 and u == u:
                        sd = math.sqrt(max(qq, 0.0) / (nn - 1))
                        if sd > 1e-12 and sd > eps * abs(mm):
                            res[t] = (u - mm) / sd
                elif u == u:
                    res[t] = u - mm
            if fine - b0 == w:
                n, mu, q = 0.0, 0.0, 0.0
                for t in range(fine - 1, b0 - 1, -1):
                    u = col[t]
                    if u == u:
                        n += 1.0
                        d = u - mu
                        mu += d / n
                        q += d * (u - mu)
                    k = t - b0
                    Sn[k] = n
                    Sm[k] = mu
                    Sq[k] = q
        out[:, i] = res
    return out


@nb.njit(cache=True)
def coppia(x, y, w, tipo, minimo, eps):
    """come `completa` per legame, beta e pendenza, in variabili semplici: piu' veloce."""
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    S = np.zeros((w, 6))
    for i in range(N):
        cx = x[:, i].copy()
        cy = y[:, i].copy()
        res = np.full(T, np.nan, np.float32)
        for b0 in range(0, T, w):
            fine = min(b0 + w, T)
            n, mx, my, qx, qy, qxy = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
            for t in range(b0, fine):
                u, v = cx[t], cy[t]
                if u == u and v == v:
                    n += 1.0
                    dx = u - mx
                    dy = v - my
                    mx += dx / n
                    my += dy / n
                    qx += dx * (u - mx)
                    qy += dy * (v - my)
                    qxy += dx * (v - my)
                s = t - w + 1
                nn, ax, ay, cxx, cyy, cxy = n, mx, my, qx, qy, qxy
                if s > 0 and s % w != 0:
                    k = s % w
                    na = S[k, 0]
                    if n == 0:
                        nn, ax, ay, cxx, cyy, cxy = S[k, 0], S[k, 1], S[k, 2], S[k, 3], S[k, 4], S[k, 5]
                    elif na > 0:
                        nn = na + n
                        dx = mx - S[k, 1]
                        dy = my - S[k, 2]
                        cxx = S[k, 3] + qx + dx * dx * na * n / nn
                        cyy = S[k, 4] + qy + dy * dy * na * n / nn
                        cxy = S[k, 5] + qxy + dx * dy * na * n / nn
                        ax = S[k, 1] + dx * n / nn
                        ay = S[k, 2] + dy * n / nn
                if nn < minimo:
                    continue
                if tipo == LEGAME:
                    sx = math.sqrt(max(cxx, 0.0) / nn)
                    sy = math.sqrt(max(cyy, 0.0) / nn)
                    if sx > 1e-12 and sy > 1e-12 and sx > eps * abs(ax) and sy > eps * abs(ay):
                        res[t] = (cxy / nn) / (sx * sy)
                else:
                    sy = math.sqrt(max(cyy, 0.0) / nn)
                    if sy > 1e-12 and sy > eps * abs(ay) or (tipo == PEND and cyy > 0):
                        res[t] = cxy / cyy
            if fine - b0 == w:
                n, mx, my, qx, qy, qxy = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
                for t in range(fine - 1, b0 - 1, -1):
                    u, v = cx[t], cy[t]
                    if u == u and v == v:
                        n += 1.0
                        dx = u - mx
                        dy = v - my
                        mx += dx / n
                        my += dy / n
                        qx += dx * (u - mx)
                        qy += dy * (v - my)
                        qxy += dx * (v - my)
                    k = t - b0
                    S[k, 0], S[k, 1], S[k, 2], S[k, 3], S[k, 4], S[k, 5] = n, mx, my, qx, qy, qxy
        out[:, i] = res
    return out


def mobile(x, y, w, tipo, minimo, eps):
    if tipo in (MEDIA, SOMMA, DEV, Z, SOPRA_MEDIA):
        return leggera(x, w, tipo, minimo, eps)
    if tipo in (LEGAME, BETA, PEND):
        return coppia(x, y, w, tipo, minimo, eps)
    return completa(x, y, w, tipo, minimo, eps)


@nb.njit(cache=True)
def completa(x, y, w, tipo, minimo, eps):
    """statistiche sulla finestra [t-w+1, t] con blocchi di ampiezza w (prefisso + suffisso, nessuna sottrazione)."""
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    F = np.zeros(7)
    o = np.zeros(7)
    B = np.zeros((w, 7))
    Bprec = np.zeros((w, 7))
    for i in range(N):
        for b0 in range(0, T, w):
            fine = min(b0 + w, T)
            F[:] = 0.0
            for t in range(b0, fine):
                u, v = x[t, i], y[t, i]
                if u == u and v == v:
                    _agg(F, u, v)
                s = t - w + 1
                if s <= 0 or s % w == 0:
                    o[:] = F
                else:
                    _unisci(Bprec[s % w], F, o)
                n = o[0]
                if n < minimo:
                    continue
                if tipo == MEDIA:
                    out[t, i] = o[1]
                elif tipo == SOMMA:
                    out[t, i] = o[1] * n
                elif tipo == DEV:
                    if n >= 2:
                        out[t, i] = math.sqrt(max(o[3], 0.0) / (n - 1))
                elif tipo == Z:
                    if n >= 2 and u == u:
                        sd = math.sqrt(max(o[3], 0.0) / (n - 1))
                        if sd > 1e-12 and sd > eps * abs(o[1]):
                            out[t, i] = (u - o[1]) / sd
                elif tipo == ASIM:
                    m2 = o[3] / n
                    if m2 > 1e-24 and math.sqrt(m2) > eps * abs(o[1]):
                        out[t, i] = (o[6] / n) / (m2 * math.sqrt(m2))
                elif tipo == SOPRA_MEDIA:
                    if u == u:
                        out[t, i] = u - o[1]
                elif tipo == LEGAME:
                    sx = math.sqrt(max(o[3], 0.0) / n)
                    sy = math.sqrt(max(o[4], 0.0) / n)
                    if sx > 1e-12 and sy > 1e-12 and sx > eps * abs(o[1]) and sy > eps * abs(o[2]):
                        out[t, i] = (o[5] / n) / (sx * sy)
                elif tipo == BETA or tipo == PEND:
                    sy = math.sqrt(max(o[4], 0.0) / n)
                    if sy > 1e-12 and sy > eps * abs(o[2]) or (tipo == PEND and o[4] > 0):
                        out[t, i] = o[5] / o[4]
            if fine - b0 == w:
                F[:] = 0.0
                for t in range(fine - 1, b0 - 1, -1):
                    u, v = x[t, i], y[t, i]
                    if u == u and v == v:
                        _agg(F, u, v)
                    Bprec[t - b0] = F
    return out


@nb.njit(cache=True)
def estremo(x, w, segno, minimo):
    """massimo (segno=1) o minimo (segno=-1) sulla finestra."""
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    S = np.zeros(w)
    C = np.zeros(w, np.int64)
    for i in range(N):
        for b0 in range(0, T, w):
            fine = min(b0 + w, T)
            m, c = -np.inf, 0
            for t in range(b0, fine):
                u = x[t, i] * segno
                if u == u:
                    m = max(m, u)
                    c += 1
                s = t - w + 1
                mm, cc = m, c
                if s > 0 and s % w != 0:
                    mm = max(mm, S[s % w])
                    cc += C[s % w]
                if cc >= minimo:
                    out[t, i] = mm * segno
            if fine - b0 == w:
                m, c = -np.inf, 0
                for t in range(fine - 1, b0 - 1, -1):
                    u = x[t, i] * segno
                    if u == u:
                        m = max(m, u)
                        c += 1
                    S[t - b0] = m
                    C[t - b0] = c
    return out


@nb.njit(cache=True)
def rango_t(x, w, minimo):
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    for i in range(N):
        col = x[:, i].copy()
        for t in range(T):
            u = col[t]
            if u != u:
                continue
            c = 0
            n = 0
            for k in range(max(0, t - w + 1), t + 1):
                v = col[k]
                c += v <= u
                n += v == v
            if n >= minimo:
                out[t, i] = c / n
    return out


@nb.njit(cache=True)
def media_esp(x, w, minimo):
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    a = 2.0 / (w + 1.0)
    for i in range(N):
        s = np.nan
        n = 0
        for t in range(T):
            u = x[t, i]
            if u == u:
                s = u if s != s else s + a * (u - s)
                n += 1
            if t >= w and x[t - w, i] == x[t - w, i]:
                n -= 1
            if n >= minimo:
                out[t, i] = s
    return out


@nb.njit(cache=True)
def ordina(v, n, o, tmp):
    """indici di v[:n] in ordine crescente: inserimento a blocchi di 16, poi fusione."""
    for a in range(0, n, 16):
        b = min(a + 16, n)
        for k in range(a, b):
            j = k - 1
            u = v[k]
            while j >= a and v[o[j]] > u:
                o[j + 1] = o[j]
                j -= 1
            o[j + 1] = k
    w = 16
    while w < n:
        for a in range(0, n, 2 * w):
            med = min(a + w, n)
            b = min(a + 2 * w, n)
            i, j = a, med
            for k in range(a, b):
                if i < med and (j >= b or v[o[i]] <= v[o[j]]):
                    tmp[k] = o[i]
                    i += 1
                else:
                    tmp[k] = o[j]
                    j += 1
        o[:n] = tmp[:n]
        w *= 2


@nb.njit(cache=True)
def fra_titoli(x, M, tipo):
    """0 rango (0..1, pari merito in media), 1 scarto dalla media, 2 media. Solo i titoli presenti (M) con un valore."""
    T, N = x.shape
    out = np.full((T, N), np.nan, np.float32)
    v = np.zeros(N)
    idx = np.zeros(N, np.int64)
    o = np.zeros(N, np.int64)
    tmp = np.zeros(N, np.int64)
    for t in range(T):
        n = 0
        for i in range(N):
            u = x[t, i]
            if M[t, i] and u == u:
                v[n] = u
                idx[n] = i
                n += 1
        if n == 0:
            continue
        if tipo == 0:
            if n == 1:
                out[t, idx[0]] = 0.5
                continue
            ordina(v, n, o, tmp)
            a = 0
            while a < n:
                b = a
                while b + 1 < n and v[o[b + 1]] == v[o[a]]:
                    b += 1
                for k in range(a, b + 1):
                    out[t, idx[o[k]]] = (a + b) / 2.0 / (n - 1)
                a = b + 1
        else:
            lo = v[0]
            hi = v[0]
            s = 0.0
            for k in range(n):
                s += v[k]
                lo = min(lo, v[k])
                hi = max(hi, v[k])
            m = lo if lo == hi else s / n
            for k in range(n):
                out[t, idx[k]] = v[k] - m if tipo == 1 else m
    return out


def ritardo(x, k):
    out = np.full_like(x, np.nan)
    out[k:] = x[:-k]
    return out


def pulisci(a):
    a = np.asarray(a, np.float32)
    a[~np.isfinite(a)] = np.nan
    return a


# ---------------------------------------------------------------- formule
# nodo: ('L'|'X', fonte, campo) oppure ('meno', (fonte, a, b)) oppure (nome, parametro, figlio...)
FONTI = ["SPY", "QQQ", "TLT", "IEF", "GLD", "HYG", "UUP", "VIX"]
LX = ["var", "sopra_media", "dal_massimo", "dal_minimo", "rango_tL", "pendenza", "dispersione"]
XX_W = ["media", "media_esp", "dev", "massimo", "minimo", "somma", "rango_t", "z_t", "asimmetria"]
XX_K = ["ritardo", "diff"]
XX_0 = ["neg", "ass", "segno", "positivo", "rango_titoli", "scarto_titoli", "media_titoli"]
UNO = XX_W + XX_K + XX_0 + ["sopra"]
DUE = ["+", "-", "*", "diviso", "maggiore", "max2", "min2", "corr", "beta"]
SOGLIE = [-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0]
OPS = LX + ["meno"] + UNO + DUE + ["se"]
ARGS = {**{o: ("L",) for o in LX}, **{o: ("X",) for o in UNO}, **{o: ("X", "X") for o in DUE}, "se": ("X", "X", "X")}
COMM = {"+", "*", "max2", "min2"}
MAX_PROF, MAX_NODI = 6, 20


def tipo_par(op):
    if op in LX or op in XX_W or op in ("corr", "beta"):
        return "w"
    if op in XX_K:
        return "k"
    return "c" if op == "sopra" else None


def min_w(op):
    return 3 if op == "pendenza" else 10 if op in ("asimmetria", "corr", "beta") else 2


def logint(rng, a, b):
    return int(round(math.exp(rng.uniform(math.log(a), math.log(b)))))


def estrai_par(rng, op):
    t = tipo_par(op)
    if t == "w":
        return logint(rng, min_w(op), 252)
    if t == "k":
        return logint(rng, 1, 63)
    if t == "c":
        return SOGLIE[int(rng.integers(len(SOGLIE)))]
    return None


class Grammatica:
    def __init__(self, azioni):
        self.azioni = azioni
        prezzi = ["lO", "lH", "lL", "lC"]
        self.campi = {}
        for f in ["io"] + FONTI:
            L = prezzi + ([] if f == "VIX" else ["lV", "lD"])
            X = ["r", "notte", "giorno", "amp", "pos", "ombra_su", "ombra_giu", "corpo"] + ([] if f == "VIX" else ["dv"])
            if f == "io":
                L = L + ["rel"]
                if azioni:
                    L, X = ["lO", "lC", "lV", "lD", "rel"], ["r", "notte", "giorno", "dv"]
            self.campi[f] = {"L": L, "X": X}

    def fonte(self, rng):
        return "io" if rng.random() < 0.6 else FONTI[int(rng.integers(len(FONTI)))]

    def foglia(self, rng, tipo):
        f = self.fonte(rng)
        c = self.campi[f][tipo]
        c = c[int(rng.integers(len(c)))]
        if c == "rel":
            c = "rel_" + FONTI[int(rng.integers(len(FONTI)))]
        return (tipo, f, c)

    def meno(self, rng):
        f = self.fonte(rng)
        p = ["lO", "lC"] if (self.azioni and f == "io") else ["lO", "lH", "lL", "lC"]
        a, b = rng.choice(len(p), 2, replace=False)
        return ("meno", (f, p[int(a)], p[int(b)]))

    def albero(self, rng, tipo, prof, pieno, radice=False):
        if tipo == "L":
            return self.foglia(rng, "L")
        if prof <= 1 or (not pieno and not radice and rng.random() < 0.3):
            return self.foglia(rng, "X")
        op = OPS[int(rng.integers(len(OPS)))]
        if op == "meno":
            return self.meno(rng)
        return (op, estrai_par(rng, op)) + tuple(self.albero(rng, a, prof - 1, pieno) for a in ARGS[op])

    def nuova(self, rng, pieno=None):
        pieno = rng.random() < 0.5 if pieno is None else pieno
        d = int(rng.integers(2, 6))
        while True:
            a = self.albero(rng, "X", d, pieno, radice=True)
            if nodi(a) <= MAX_NODI and profondita(a) <= MAX_PROF:
                return a


def e_foglia(a):
    return a[0] in ("L", "X")


def figli(a):
    return () if e_foglia(a) or a[0] == "meno" else a[2:]


def nodi(a):
    if a[0] == "meno":
        return 3
    return 1 + sum(nodi(c) for c in figli(a))


def profondita(a):
    if a[0] == "meno":
        return 2
    return 1 + max((profondita(c) for c in figli(a)), default=0)


def testo(a):
    if e_foglia(a):
        return f"{a[1]}.{a[2]}"
    if a[0] == "meno":
        f, x, y = a[1]
        return f"meno({f}.{x},{f}.{y})"
    c = [testo(x) for x in a[2:]]
    if a[0] in COMM:
        c.sort()
    if a[1] is not None:
        c = [f"{a[1]:g}" if a[0] == "sopra" else str(a[1])] + c
    return f"{a[0]}({','.join(c)})"


def percorsi(a, pre=()):
    """(percorso, tipo) di ogni nodo; 'meno' e' un blocco."""
    out = [(pre, "L" if a[0] == "L" else "X")]
    for j, c in enumerate(figli(a)):
        out += percorsi(c, pre + (j,))
    return out


def prendi(a, p):
    for j in p:
        a = a[2 + j]
    return a


def metti(a, p, nuovo):
    if not p:
        return nuovo
    c = list(a)
    c[2 + p[0]] = metti(a[2 + p[0]], p[1:], nuovo)
    return tuple(c)


def scambia(g, rng, a, b):
    pa = percorsi(a)
    p, t = pa[int(rng.integers(len(pa)))]
    pb = [q for q, u in percorsi(b) if u == t]
    return metti(a, p, prendi(b, pb[int(rng.integers(len(pb)))])) if pb else None


def ramo_nuovo(g, rng, a):
    pa = percorsi(a)
    p, t = pa[int(rng.integers(len(pa)))]
    return metti(a, p, g.albero(rng, t, int(rng.integers(1, 4)), False, radice=False))


def cambia(g, rng, a):
    pa = percorsi(a)
    p, t = pa[int(rng.integers(len(pa)))]
    n = prendi(a, p)
    if e_foglia(n):
        return metti(a, p, g.foglia(rng, n[0]))
    if n[0] == "meno":
        return metti(a, p, g.meno(rng))
    op = n[0]
    gruppo = [o for o in OPS if o != "meno" and ARGS[o] == ARGS[op] and o != op]
    if tipo_par(op) and (rng.random() < 0.5 or not gruppo):
        return metti(a, p, (op, estrai_par(rng, op)) + n[2:])
    if not gruppo:
        return None
    nuovo = gruppo[int(rng.integers(len(gruppo)))]
    if tipo_par(nuovo) == tipo_par(op) and tipo_par(op) == "w":
        par = max(n[1], min_w(nuovo))
    elif tipo_par(nuovo) == tipo_par(op):
        par = n[1]
    else:
        par = estrai_par(rng, nuovo)
    return metti(a, p, (nuovo, par) + n[2:])


def scala(a, k):
    """finestre e ritardi moltiplicati per k (stabilita')."""
    if e_foglia(a) or a[0] == "meno":
        return a
    op, par = a[0], a[1]
    t = tipo_par(op)
    if t == "w":
        par = int(min(252, max(min_w(op), round(par * k))))
    elif t == "k":
        par = int(min(63, max(1, round(par * k))))
    return (op, par) + tuple(scala(c, k) for c in a[2:])


def da_json(x):
    if x[0] in ("L", "X"):
        return tuple(x)
    if x[0] == "meno":
        return ("meno", tuple(x[1]))
    return (x[0], x[1]) + tuple(da_json(c) for c in x[2:])


# ---------------------------------------------------------------- valutazione
class Valuta:
    """d: 'io' {campo: T x N float32}, 'mercato' {(fonte, campo): T}, 'pres' (con barra), 'M' (presenti per i confronti fra titoli:
    fondi = con barra, azioni = nell'universo con barra). Tiene in memoria i rami comuni."""

    def __init__(self, d, memoria=600_000_000):
        self.d, self.cache, self.peso, self.max = d, {}, 0, memoria
        T, N = d["M"].shape
        self.tempo = np.repeat(np.arange(T, dtype=np.float32)[:, None], N, 1)

    def __call__(self, a):
        if e_foglia(a) and a[1] == "io" and not a[2].startswith("rel_"):
            return self.d["io"][a[2]]
        k = testo(a)
        v = self.cache.pop(k, None)
        if v is None:
            v = self._foglia(a) if e_foglia(a) else self._op(a)
            self.peso += v.nbytes
            while self.peso > self.max and self.cache:
                self.peso -= self.cache.pop(next(iter(self.cache))).nbytes
        self.cache[k] = v
        return v

    def _foglia(self, a):
        """fonti di mercato: una colonna sola, uguale per tutti i titoli presenti; rel(M) = lC(io) - lC(M)."""
        if a[1] == "io":
            return self.d["io"]["lC"] - self(("L", a[2][4:], "lC"))
        v = self.d["mercato"][(a[1], a[2])]
        return np.where(self.d["pres"], v[:, None], np.float32(np.nan))

    def _op(self, a):
        op = a[0]
        if op == "meno":
            f, x, y = a[1]
            return self(("L", f, x)) - self(("L", f, y))
        par = a[1]
        c = [self(x) for x in a[2:]]
        x = c[0]
        mi = (4 * par + 4) // 5 if tipo_par(op) == "w" else 0          # almeno l'80% della finestra
        if op == "var" or op == "diff":
            return pulisci(x - ritardo(x, par))
        if op == "ritardo":
            return ritardo(x, par)
        if op == "media":
            return mobile(x, x, par, MEDIA, mi, 1e-7)
        if op == "somma":
            return mobile(x, x, par, SOMMA, mi, 1e-7)
        if op in ("dev", "dispersione"):
            return mobile(x, x, par, DEV, mi, 1e-7)
        if op == "z_t":
            return mobile(x, x, par, Z, mi, 1e-7)
        if op == "asimmetria":
            return pulisci(mobile(x, x, par, ASIM, mi, 1e-6))
        if op == "sopra_media":
            return mobile(x, x, par, SOPRA_MEDIA, mi, 1e-7)
        if op == "pendenza":
            return pulisci(mobile(x, self.tempo, par, PEND, mi, 0.0))
        if op in ("corr", "beta"):
            return pulisci(mobile(x, c[1], par, LEGAME if op == "corr" else BETA, mi, 1e-6))
        if op in ("massimo", "minimo"):
            return estremo(x, par, 1.0 if op == "massimo" else -1.0, mi)
        if op in ("dal_massimo", "dal_minimo"):
            return x - estremo(x, par, 1.0 if op == "dal_massimo" else -1.0, mi)
        if op in ("rango_t", "rango_tL"):
            return rango_t(x, par, mi)
        if op == "media_esp":
            return media_esp(x, par, mi)
        if op in ("rango_titoli", "scarto_titoli", "media_titoli"):
            return fra_titoli(x, self.d["M"], ["rango_titoli", "scarto_titoli", "media_titoli"].index(op))
        nan = np.float32(np.nan)
        with np.errstate(all="ignore"):
            if op == "neg":
                return -x
            if op == "ass":
                return np.abs(x)
            if op == "segno":
                return np.sign(x)
            if op == "positivo":
                return np.maximum(x, np.float32(0))
            if op == "sopra":
                z = mobile(x, x, 252, Z, 202, 1e-7)
                return np.where(np.isnan(z), nan, np.where(z > par, np.float32(1), np.float32(-1)))
            if op == "se":
                return np.where(np.isnan(x), nan, np.where(x > 0, c[1], c[2]))
            y = c[1]
            if op == "+":
                return pulisci(x + y)
            if op == "-":
                return pulisci(x - y)
            if op == "*":
                return pulisci(x * y)
            if op == "diviso":
                return pulisci(np.where(np.abs(y) < 1e-9, nan, x / y))
            if op == "maggiore":
                return np.where(np.isnan(x) | np.isnan(y), nan, np.where(x > y, np.float32(1), np.float32(-1)))
            if op == "max2":
                return np.maximum(x, y)
            if op == "min2":
                return np.minimum(x, y)
        raise ValueError(op)


# ---------------------------------------------------------------- da formula a posizione, fitness
@nb.njit(cache=True)
def posizione_fondi(f, M):
    p = leggera(f, 252, Z, 200, 1e-6)
    T, N = f.shape
    for t in range(T):
        for i in range(N):
            v = p[t, i]
            if not M[t, i] or v != v:
                p[t, i] = 0.0
            else:
                p[t, i] = min(3.0, max(-3.0, v))
    return p


@nb.njit(cache=True)
def posizione_azioni(f, M):
    r = fra_titoli(f, M, 0)
    T, N = f.shape
    for t in range(T):
        for i in range(N):
            v = r[t, i]
            r[t, i] = 2.0 * v - 1.0 if v == v else 0.0
    return r


def posizione(f, d):
    return posizione_azioni(f, d["M"]) if d["azioni"] else posizione_fondi(f, d["M"])


@nb.njit(cache=True)
def guadagno(p, M, R, q, spesa, togli_media):
    T, N = p.shape
    g = np.zeros(T)
    prima = np.zeros(N)
    H = np.zeros(N)
    S5 = np.zeros(N)
    for t in range(T):
        n = 0
        sm = 0.0
        for i in range(N):
            S5[i] += p[t, i]
            if t >= 5:
                S5[i] -= p[t - 5, i]
            H[i] = S5[i] / 5.0
            if M[t, i]:
                n += 1
                sm += H[i]
        if n == 0:
            prima[:] = 0.0
            continue
        tot = 0.0
        for i in range(N):
            h = H[i]
            if togli_media:
                h = h - sm / n if M[t, i] else 0.0
            if M[t, i]:
                tot += h * R[t, i] * q[t, i] - spesa[t, i] * abs(h - prima[i]) * q[t, i]
            prima[i] = h
        g[t] = tot / n
    return g


def fitness(g, blocchi, n_nodi, quota):
    if quota < 0.30:
        return -np.inf, [0.0] * len(blocchi)
    S = []
    for a, b in blocchi:
        x = g[a:b]
        sd = x.std(ddof=1)
        S.append(float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0)
    return float(np.mean(S) - 0.5 * np.std(S, ddof=1) - 0.005 * n_nodi), S


# ---------------------------------------------------------------- portafoglio
def pesi_fondi(s, M, sig, per_E, tetto):
    with np.errstate(all="ignore"):
        a = np.where(M & np.isfinite(sig), np.maximum(s, 0) / np.maximum(sig, 1e-6), 0.0)
        quota = ((s > 0) & M).sum(1) / np.maximum(M.sum(1), 1)
        E = np.minimum(1.0, 2.0 * quota) * per_E
        tot = a.sum(1)
        w = np.where(tot[:, None] > 0, a * (E / np.where(tot > 0, tot, 1.0))[:, None], 0.0)
    return media5(np.minimum(w, tetto))


def media5(w):
    c = np.zeros_like(w, dtype=np.float64)
    for k in range(5):
        c[k:] += w[: len(w) - k]
    return c / 5.0


@nb.njit(cache=True)
def conto(W, R, trad, morto, spesa, prezzo, cassa, giorni, t0, t1, soglia50, azione, ispy, px_spy, blocco201, prestito):
    """W: pesi voluti (il giorno t si scambia all'apertura di t+1). ispy >= 0: colonna dello SPY venduto, pari al valore delle colonne
    'azione' a quote intere. Restituisce rendimento, comprato, venduto, spese, scambio, ordini (da 1 $) e posizioni aperte di ogni giorno."""
    T, N = W.shape
    ordini = np.zeros(T)
    aperture = np.zeros(T)
    x = np.full(T, np.nan)
    lunghi = np.zeros(T)
    corti = np.zeros(T)
    speso = np.zeros(T)
    girato = np.zeros(T)
    h = np.zeros(N)                     # pesi andati alla deriva
    new = np.zeros(N)
    eq = 10000.0
    for t in range(t0, t1):
        valore_az = 0.0
        for i in range(N):
            w = W[t, i]
            if soglia50[i] and h[i] == 0.0 and w * eq < 50.0:
                w = 0.0
            if morto[t, i]:
                w = 0.0
            elif not trad[t, i]:
                w = h[i]
            new[i] = w
            if azione[i]:
                valore_az += w
        if ispy >= 0:
            nq = math.floor(valore_az * eq / px_spy[t])
            w = -nq * px_spy[t] / eq
            if blocco201[t] and w < h[ispy]:
                w = h[ispy]
            new[ispy] = w
        costo = 0.0
        scambio = 0.0
        for i in range(N):
            d = new[i] - h[i]
            if d != 0.0:
                v = abs(d)
                scambio += v
                if v * eq >= 1.0:
                    ordini[t] += 1
                if h[i] == 0.0:
                    aperture[t] += 1
                costo += v * spesa[t, i]
                if prezzo[t, i] > 0:
                    costo += v / prezzo[t, i] * 0.000003
                if d < 0:
                    costo += v * 20.60e-6
                    if prezzo[t, i] > 0:
                        costo += v / prezzo[t, i] * 0.000166
        comp = 0.0
        vend = 0.0
        lordo = 0.0
        for i in range(N):
            if new[i] > 0:
                comp += new[i]
            else:
                vend -= new[i]
            lordo += new[i] * R[t, i]
        lordo += max(0.0, 1.0 - comp) * cassa[t]
        lordo -= max(0.0, comp - 1.0) * 0.0675 * giorni[t] / 360.0
        lordo -= vend * prestito * giorni[t] / 360.0
        netto = (1.0 - costo) * (1.0 + lordo) - 1.0
        x[t] = netto
        lunghi[t] = comp
        corti[t] = vend
        speso[t] = costo
        girato[t] = scambio
        for i in range(N):
            h[i] = new[i] * (1.0 + R[t, i]) / (1.0 + lordo)
        eq *= 1.0 + netto
    return x, lunghi, corti, speso, girato, ordini, aperture
