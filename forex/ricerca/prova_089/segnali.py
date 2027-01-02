"""I sedici segnali, i movimenti da prevedere, i pesi mensili e le previsioni per valuta. Solo passato per ogni istante."""
import numpy as np
import pandas as pd
from scipy.optimize import nnls
from forex.ricerca.prova_089 import comune as C

NV, ND = len(C.VALUTE), len(C.PRIME)
H = (2, 6)                                                        # 60 minuti e 3 ore, in caselle di 30 minuti
UFFICI = {"JPY": "Asia/Tokyo", "AUD": "Australia/Sydney", "NZD": "Australia/Sydney", "SGD": "Asia/Singapore", "CAD": "America/Toronto",
          "MXN": "America/Mexico_City", "HKD": "Asia/Hong_Kong"}
B_SEGNALI = [0, 1, 2, 3, 6, 7, 8, 9, 11]


def serie_della_prova() -> dict:
    return {n: C.carica(n) for n in list(C.PAIA.values()) + C.GUIDE}


def taglia_serie(serie: dict, t: int) -> dict:
    return {n: (i[i < t], c[i < t]) for n, (i, c) in serie.items()}


def passato(x: np.ndarray, n: int) -> np.ndarray:
    """Somma sui n giorni prima (il giorno stesso escluso), lungo l'asse 0."""
    c = np.concatenate([np.zeros((1,) + x.shape[1:]), np.cumsum(x, axis=0)])
    d = np.arange(len(x))
    return c[d] - c[np.maximum(d - n, 0)]


def tipico(x: np.ndarray, n: int = 60, minimo: int = 30) -> np.ndarray:
    ok = np.isfinite(x)
    s = passato(np.where(ok, x * x, 0.0), n)
    k = passato(ok.astype(float), n)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.sqrt(s / k)
    return np.where((k >= minimo) & (r > 0), r, np.nan)


def costruisci(serie: dict, spente: dict, mescola: np.random.Generator | None = None) -> dict:
    """spente: {guida: [anni in cui vale zero]}. mescola: le guide prese da giorni a caso, stessa ora."""
    g = C.giorni_di_scambio()
    T = C.griglia(g)
    D = len(g)
    anni = np.asarray(g.year)
    lp = np.full((D, C.NC, NV), np.nan)
    l10, l60 = lp.copy(), lp.copy()
    segno = np.array([1.0 if C.PAIA[v].endswith("USD") else -1.0 for v in C.VALUTE])

    def valuta(j, t):
        return segno[j] * np.log(C.prezzo(serie[C.PAIA[C.VALUTE[j]]], t))

    for j in range(NV):
        lp[:, :, j], l10[:, :, j], l60[:, :, j] = valuta(j, T), valuta(j, T - 10), valuta(j, T - 60)
    g10, g60 = np.zeros((D, C.NC, 8)), np.zeros((D, C.NC, 8))
    for i, s in enumerate(C.GUIDE):
        ora = np.log(C.prezzo(serie[s], T))
        for w, G in ((10, g10), (60, g60)):
            m = ora - np.log(C.prezzo(serie[s], T - w))
            G[:, :, i] = np.where(np.isfinite(m), m, 0.0)
            G[np.isin(anni, spente.get(s, [])), :, i] = 0.0
    ordine = None
    if mescola is not None:
        ordine = mescola.permutation(D)
        g10, g60 = g10[ordine], g60[ordine]
    S = np.zeros((D, C.NC - 1, NV, 16), np.float32)
    mosse = {}
    beta10 = np.zeros((D, NV, 9))
    for w, G, prima, col in ((10, g10, l10, 0), (60, g60, l60, 1)):
        m = (lp - prima)[:, :43]
        sette = m[:, :, [C.VALUTE.index(v) for v in C.SETTE]]
        ok7 = np.isfinite(sette)
        somma7, n7 = np.where(ok7, sette, 0.0).sum(2), ok7.sum(2)
        mosse[w] = m
        for j, v in enumerate(C.VALUTE):
            mio = np.where(np.isfinite(m[:, :, j]), m[:, :, j], 0.0) if v in C.SETTE else 0.0
            mio_n = np.isfinite(m[:, :, j]).astype(int) if v in C.SETTE else 0
            comune = (somma7 - mio) / np.maximum(n7 - mio_n, 1)
            if ordine is not None:
                comune = comune[ordine]
            X = np.concatenate([G[:, :43], comune[:, :, None]], axis=2)
            y = m[:, :, j]
            ok = np.isfinite(y)
            Xo = np.where(ok[:, :, None], X, 0.0)
            A = passato(np.einsum("dki,dkj->dij", Xo, Xo), 120)
            b = passato(np.einsum("dki,dk->di", Xo, np.where(ok, y, 0.0)), 120)
            traccia = np.trace(A, axis1=1, axis2=2)
            buono = (np.arange(D) >= 120) & (traccia > 0)
            beta = np.zeros((D, 9))
            pen = 0.01 * traccia[buono] / 9
            beta[buono] = np.linalg.solve(A[buono] + pen[:, None, None] * np.eye(9), b[buono][:, :, None])[:, :, 0]
            if w == 10:
                beta10[:, j] = beta
            chiesto = X * beta[:, None, :]
            S[:, :, j, 0 + col] = chiesto[:, :, :6].sum(2)
            S[:, :, j, 2 + col] = chiesto[:, :, 6:8].sum(2)
            S[:, :, j, 4 + col] = chiesto[:, :, 8]
            S[:, :, j, 6 + col] = np.where(ok & (np.arange(D) >= 120)[:, None], chiesto.sum(2) - np.where(ok, y, 0.0), 0.0)
    I = T[:, :43]
    londra = lambda h: C.da_locale(g, h, "Europe/London")[:, None]
    jpy = C.VALUTE.index("JPY")
    tokyo9 = C.da_locale(g, 9, "Asia/Tokyo")[:, None]
    # 9: mattina dello yen
    v9 = valuta(jpy, londra(8)) - valuta(jpy, tokyo9)
    S[:, :, jpy, 8] = np.where((I >= londra(8 + 10 / 60)) & (I <= londra(16 + 10 / 60)), v9, 0.0)
    # 10: apertura di Londra
    acceso = (I >= londra(8 + 40 / 60)) & (I <= londra(16 + 10 / 60))
    for j in range(NV):
        S[:, :, j, 9] = np.where(acceso, valuta(j, londra(8.5)) - valuta(j, londra(8)), 0.0)
    # 11: fine giornata
    prec = np.concatenate([np.full((1, NV), np.nan), lp[:-1, 42]])
    for k in (41, 42):
        S[:, k, :, 10] = lp[:, 41] - prec
    # 12: crollo della borsa americana
    p16 = np.log(C.prezzo(serie["SPXUSD"], C.da_locale(g, 16, C.NY)))
    r = np.r_[np.nan, np.diff(p16)]
    typ = tipico(r)
    with np.errstate(invalid="ignore"):
        crollo = np.where(r <= -1.5 * typ, -r / typ, 0.0)
    crollo[np.isin(anni, spente.get("SPXUSD", []))] = 0.0
    ieri = np.r_[0.0, crollo[:-1]]
    if ordine is not None:
        ieri = ieri[ordine]
    acc = (I >= C.da_locale(g, 8 + 10 / 60, "Asia/Tokyo")[:, None]) & (I <= C.da_locale(g, 14 + 40 / 60, "Asia/Tokyo")[:, None])
    S[:, :, jpy, 11] = np.where(acc, ieri[:, None], 0.0)
    # 13 e 14: cambi di riferimento
    prima, dopo = np.zeros(I.shape, bool), np.zeros(I.shape, bool)
    for ore, fuso in ((9 + 55 / 60, "Asia/Tokyo"), (14.25, "Europe/Berlin"), (16.0, "Europe/London")):
        f = C.da_locale(g, ore, fuso)[:, None]
        prima |= (I >= f - 120) & (I < f)
        dopo |= (I > f) & (I <= f + 120)
    S[:, :, :, 12] = -prima[:, :, None].astype(np.float32)
    S[:, :, :, 13] = dopo[:, :, None].astype(np.float32)
    # 15: ore d'ufficio
    istanti = pd.to_datetime(I.ravel() * 60, unit="s", utc=True)
    def ufficio(fuso):
        t = istanti.tz_convert(fuso)
        return np.asarray((t.hour >= 9) & (t.hour < 17) & (t.dayofweek < 5)).reshape(I.shape)
    ny = ufficio(C.NY)
    cache = {}
    for j, v in enumerate(C.VALUTE):
        z = UFFICI.get(v, "Europe/London")
        if z not in cache:
            cache[z] = ufficio(z)
        S[:, :, j, 14] = ny.astype(np.float32) - cache[z].astype(np.float32)
    # 16: la stessa mezz'ora
    r30 = lp[:, 1:] - lp[:, :-1]
    ok = np.isfinite(r30)
    somma, n = passato(np.where(ok, r30, 0.0), 40), passato(ok.astype(float), 40)
    S[:, :, :, 15] = np.where(n >= 20, somma / np.maximum(n, 1), 0.0)
    S = np.nan_to_num(S, copy=False)
    for s in range(16):                                            # ampiezza media dei 250 giorni prima, sulle 12 valute principali
        x = np.abs(S[:, :, :ND, s]).astype(float)
        somma, n = passato(x.sum((1, 2)), 250), passato((x > 0).sum((1, 2)).astype(float), 250)
        amp = np.where((n > 0) & (somma > 0), somma / np.maximum(n, 1), np.inf)
        S[:, :, :, s] = np.clip(S[:, :, :, s] / amp[:, None, None], -5, 5)
    typ, y = [], []
    for h in H:
        fine = np.minimum(np.arange(43) + h, C.K40)
        mossa = lp[:, fine] - lp[:, :43]
        t = tipico(mossa)
        typ.append(t)
        with np.errstate(invalid="ignore"):
            y.append(mossa / t)
    return {"g": g, "T": T, "S": S, "lp": lp, "typ": typ, "y": y, "valida": np.isfinite(lp[:, :43]), "beta10": beta10}


def esempi(c: dict) -> list:
    """Per ogni distanza le somme giorno per giorno di X'X e X'y sulle 12 valute principali."""
    g, S = c["g"], c["S"]
    D = len(g)
    da = np.searchsorted(g, pd.Timestamp("2013-07-01"))
    out = []
    for y in c["y"]:
        A, b = np.zeros((D, 16, 16)), np.zeros((D, 16))
        for d in range(da, D):
            yy = y[d, :, :ND]
            ok = np.isfinite(yy)
            X = S[d, :, :ND][ok].astype(float)
            A[d] = X.T @ X
            b[d] = X.T @ yy[ok]
        out.append((A, b))
    return out


def pesi(c: dict, ex: list, usati: list) -> tuple:
    """Pesi [mese, distanza, 16] rifatti il primo giorno di scambio del mese con i giorni prima; e il mese di ogni giorno."""
    g = c["g"]
    mese = np.asarray((g.year - 2013) * 12 + g.month - 1)
    primi = np.unique(mese, return_index=True)[1]
    gg = np.asarray((g - g[0]).days, float)
    W = np.zeros((len(primi), 2, 16))
    for i, p in enumerate(primi):
        if g[p] < pd.Timestamp("2013-08-01"):
            continue
        q = 0.5 ** ((gg[p] - gg[:p]) / 730.5)
        for h in range(2):
            A = np.tensordot(q, ex[h][0][:p], 1)[np.ix_(usati, usati)]
            b = (q @ ex[h][1][:p])[usati]
            A = A + 0.01 * np.trace(A) / len(usati) * np.eye(len(usati))
            L = np.linalg.cholesky(A)
            W[i, h, usati] = nnls(L.T, np.linalg.solve(L, b), maxiter=2000)[0]
    return W, mese


def previsioni(c: dict, W: np.ndarray, mese: np.ndarray) -> tuple:
    """F[giorno, istante, valuta (+ dollaro), distanza] e se la valuta si può decidere."""
    D = len(c["g"])
    F = np.zeros((D, 43, NV + 1, 2))
    valida = np.ones((D, 43, NV + 1), bool)
    for h in range(2):
        z = np.einsum("dkvs,ds->dkv", c["S"], W[mese, h])
        f = z * c["typ"][h]
        F[:, :, :NV, h] = np.nan_to_num(f)
        valida[:, :, :NV] &= c["valida"] & np.isfinite(c["typ"][h])
    return F, valida
