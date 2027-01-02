"""Prova 044: i 68 segnali, le 4 tendenze lunghe e i 6 filtri (sezioni 6 e 7 delle regole). Ingresso: candele valide in fila (o h l c)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from numba import njit
from numpy.lib.stride_tricks import sliding_window_view as finestre

NOMI = ("T1a T1b T2a T2b T3a T3b T4 T5 T6 T7a T7b T8 T9 T10 T11 T12 T13 T14 T15 T16 T17a T17b T18 T19 "
        "F1a F1b F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13 F14 R1a R1b R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 A1 A2 A3 A4 A5 A6 "
        "C1 C2 C3 C4 C5 C6 C7 C8 C9 C10").split()
FAMIGLIE = ["tendenza"] * 24 + ["forza"] * 15 + ["ritorno"] * 13 + ["ampiezza"] * 6 + ["figure"] * 10
LUNGHE, FILTRI = ["G1", "G2", "G3", "G4"], ["V1", "V2", "V3", "V4", "V5", "V6"]
EPS = 1e-9


def S(x): return pd.Series(x)
def sma(x, n): return S(x).rolling(n).mean().to_numpy()
def dev(x, n): return S(x).rolling(n).std(ddof=0).to_numpy()
def massimo(x, n): return S(x).rolling(n).max().to_numpy()
def minimo(x, n): return S(x).rolling(n).min().to_numpy()
def somma(x, n): return S(x).rolling(n).sum().to_numpy()


def media(x, n, peso):
    """Media esponenziale dal primo valore valido; vuota finché non ci sono n valori. Un valore vuoto in mezzo non muove la media."""
    x = np.asarray(x, float); y = S(x).ewm(alpha=peso, adjust=False, ignore_na=True).mean().to_numpy().copy()
    visti = np.cumsum(~np.isnan(x)); y[visti < n] = np.nan
    return y


def ema(x, n): return media(x, n, 2 / (n + 1))
def wil(x, n): return media(x, n, 1 / n)


def prima(x, k=1):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]
    return y


def wma(x, n):
    y = np.full(len(x), np.nan); p = np.arange(1, n + 1, dtype=float)
    if len(x) >= n: y[n - 1:] = finestre(x, n) @ p / p.sum()
    return y


def div(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(np.abs(b) > 0, a / np.where(b == 0, 1, b), np.nan)


def segno(x, scala=1.0):
    x = np.nan_to_num(np.asarray(x, float)); tol = EPS * np.abs(np.nan_to_num(scala))
    return ((x > tol).astype(np.int8) - (x < -tol).astype(np.int8))


def banda(x, basso, alto):
    """+1 sopra alto, -1 sotto basso."""
    return (np.nan_to_num(x, nan=-np.inf) > alto).astype(np.int8) - (np.nan_to_num(x, nan=np.inf) < basso).astype(np.int8)


def bit(piu, meno): return piu.astype(np.int8) - meno.astype(np.int8)


@njit(cache=False)
def tiene(entra_su, entra_giu, esce_su, esce_giu, fermo):
    """Lo stato resta finché non scatta l'uscita o l'entrata opposta."""
    n = len(entra_su); y = np.zeros(n, np.int8); s = 0
    for i in range(n):
        if not fermo[i]:
            if (s == 1 and esce_su[i]) or (s == -1 and esce_giu[i]): s = 0
            if entra_su[i]: s = 1
            elif entra_giu[i]: s = -1
            y[i] = s
    return y


def stato(su, giu, esce_su=None, esce_giu=None, fermo=None):
    n = len(su); no = np.zeros(n, bool)
    return tiene(su, giu, no if esce_su is None else esce_su, no if esce_giu is None else esce_giu, no if fermo is None else fermo)


def ritorno(v, basso, alto, centro):
    """Si compra sotto `basso`, si vende sopra `alto`, si esce oltre il centro."""
    f = np.isnan(v); w = np.nan_to_num(v, nan=centro)
    return stato(w < basso, w > alto, w > centro, w < centro, f)


def validi(piu, meno, n):
    """La figura vale la candela in cui si chiude e le n-1 dopo; una opposta la sostituisce."""
    e = bit(piu, meno); i = np.arange(len(e)); ultimo = np.maximum.accumulate(np.where(e != 0, i, -10 ** 9))
    return np.where(i - ultimo < n, e[np.clip(ultimo, 0, None)], 0).astype(np.int8)


@njit(cache=False)
def sar(h, l, c, passo=0.02, tetto=0.2):
    n = len(c); y = np.zeros(n, np.int8)
    su = c[1] >= c[0]; s = min(l[0], l[1]) if su else max(h[0], h[1]); ep = max(h[0], h[1]) if su else min(l[0], l[1]); af = passo
    y[1] = 1 if su else -1
    for i in range(2, n):
        s = s + af * (ep - s)
        if su:
            s = min(s, l[i - 1], l[i - 2])
            if l[i] < s: su = False; s = ep; ep = l[i]; af = passo
            elif h[i] > ep: ep = h[i]; af = min(af + passo, tetto)
        else:
            s = max(s, h[i - 1], h[i - 2])
            if h[i] > s: su = True; s = ep; ep = h[i]; af = passo
            elif l[i] < ep: ep = l[i]; af = min(af + passo, tetto)
        y[i] = 1 if su else -1
    return y


@njit(cache=False)
def supertrend(alta, bassa, c):
    n = len(c); y = np.zeros(n, np.int8); s = 0; a = np.nan; b = np.nan
    for i in range(n):
        if np.isnan(alta[i]): continue
        if np.isnan(a): a = alta[i]; b = bassa[i]; continue
        if c[i] > a: s = 1
        elif c[i] < b: s = -1
        a = alta[i] if (alta[i] < a or c[i - 1] > a) else a
        b = bassa[i] if (bassa[i] > b or c[i - 1] < b) else b
        y[i] = s
    return y


@njit(cache=False)
def kama(c, er):
    y = np.full(len(c), np.nan); v = np.nan
    for i in range(10, len(c)):
        if np.isnan(v): v = c[i]
        else:
            k = (er[i] * (2 / 3 - 2 / 31) + 2 / 31) ** 2; v = v + k * (c[i] - v)
        y[i] = v
    return y


@njit(cache=False)
def apertura_ha(o, c, hc):
    y = np.empty(len(c)); y[0] = (o[0] + c[0]) / 2
    for i in range(1, len(c)): y[i] = (y[i - 1] + hc[i - 1]) / 2
    return y


@njit(cache=False)
def fisher(z, fermo):
    n = len(z); f = np.zeros(n); x = 0.0; v = 0.0
    for i in range(n):
        x = (0.66 * (z[i] - 0.5) if not fermo[i] else 0.0) + 0.67 * x
        x = min(0.999, max(-0.999, x))
        v = 0.5 * np.log((1 + x) / (1 - x)) + 0.5 * v
        f[i] = v
    return f


def _comuni(o, h, l, c):
    c1 = prima(c); tr = np.fmax(h - l, np.fmax(np.abs(h - c1), np.abs(l - c1)))
    su = h - prima(h); giu = prima(l) - l
    pdm = np.where((su > 0) & (su > giu), su, 0.0); mdm = np.where((giu > 0) & (giu > su), giu, 0.0); pdm[0] = mdm[0] = np.nan
    return c1, tr, pdm, mdm


def segnali(d: pd.DataFrame) -> np.ndarray:
    o, h, l, c = (d[k].to_numpy(float) for k in "ohlc"); n = len(c); i = np.arange(n)
    c1, tr, pdm, mdm = _comuni(o, h, l, c); atr = wil(tr, 14); med = (h + l) / 2; tip = (h + l + c) / 3; dc = c - c1
    y = {}
    for nome, k in (("T1a", 20), ("T1b", 100)): y[nome] = segno(c - sma(c, k), c)
    for nome, a, b in (("T2a", 10, 50), ("T2b", 50, 200)): y[nome] = segno(sma(c, a) - sma(c, b), c)
    for nome, a, b in (("T3a", 9, 21), ("T3b", 20, 50)): y[nome] = segno(ema(c, a) - ema(c, b), c)
    a5, a10, a20 = sma(c, 5), sma(c, 10), sma(c, 20)
    y["T4"] = bit((a5 > a10 + EPS * c) & (a10 > a20 + EPS * c), (a5 < a10 - EPS * c) & (a10 < a20 - EPS * c))
    M = ema(c, 12) - ema(c, 26)
    y["T5"] = segno(M - ema(M, 9), c); y["T6"] = segno(M, c)
    for nome, k in (("T7a", 20), ("T7b", 100)): y[nome] = segno(wma(c, k) - sma(c, k), c)
    au = np.full(n, np.nan); ag = np.full(n, np.nan)
    au[25:] = 100 * (25 - np.argmax(finestre(h, 26)[:, ::-1], axis=1)) / 25
    ag[25:] = 100 * (25 - np.argmin(finestre(l, 26)[:, ::-1], axis=1)) / 25
    y["T8"] = banda(au - ag, -50, 50)
    y["T9"] = sar(h, l, c)
    a10w = wil(tr, 10); y["T10"] = supertrend(med + 3 * a10w, med - 3 * a10w, c)
    tk = (massimo(h, 9) + minimo(l, 9)) / 2; kj = (massimo(h, 26) + minimo(l, 26)) / 2
    y["T11"] = segno(tk - kj, c)
    A = prima((tk + kj) / 2, 26); B = prima((massimo(h, 52) + minimo(l, 52)) / 2, 26); pieno = ~(np.isnan(A) | np.isnan(B))
    y["T12"] = bit(pieno & (c > np.fmax(A, B)), pieno & (c < np.fmin(A, B)))
    wp, wm = wil(pdm, 14), wil(mdm, 14); y["T13"] = segno(wp - wm, tr)
    y["T14"] = segno(somma(np.abs(h - prima(l)), 14) - somma(np.abs(l - prima(h)), 14), c)
    X = wma(2 * wma(c, 10) - wma(c, 20), 4); y["T15"] = segno(X - prima(X), c)
    den = somma(np.abs(dc), 10); er = div(np.abs(c - prima(c, 10)), den); K = kama(c, np.nan_to_num(er))
    y["T16"] = np.where(den > 0, segno(c - K, c), 0).astype(np.int8)
    for nome, k in (("T17a", 20), ("T17b", 55)):
        y[nome] = stato(c > prima(massimo(h, k)), c < prima(minimo(l, k)))
    hc = (o + h + l + c) / 4; y["T18"] = segno(hc - apertura_ha(o, c, hc), c)
    T = ema(ema(ema(c, 15), 15), 15); y["T19"] = segno(T - prima(T), c)
    for nome, k in (("F1a", 10), ("F1b", 50)): y[nome] = segno(c - prima(c, k), c)
    def rsi(k):
        g = wil(np.where(np.isnan(dc), np.nan, np.maximum(dc, 0)), k); p = wil(np.where(np.isnan(dc), np.nan, np.maximum(-dc, 0)), k)
        return 100 * div(g, g + p)
    r14 = rsi(14); y["F2"] = banda(r14, 45, 55)
    hh, ll = massimo(h, 14), minimo(l, 14); k3 = sma(100 * div(c - ll, hh - ll), 3); d3 = sma(k3, 3); y["F3"] = segno(k3 - d3, 100)
    sm = sma(tip, 20); sam = np.full(n, np.nan)
    sam[19:] = np.abs(finestre(tip, 20) - sm[19:, None]).mean(axis=1)
    sam = np.where(sam > EPS * c, sam, 0.0); cci = div(tip - sm, 0.015 * sam); y["F4"] = banda(cci, -100, 100)
    y["F5"] = segno(div(ema(ema(dc, 25), 13), ema(ema(np.abs(dc), 25), 13)))
    AO = sma(med, 5) - sma(med, 34); y["F6"] = segno(AO, c); y["F7"] = segno(AO - sma(AO, 5), c)
    su14 = somma(np.maximum(dc, 0), 14); gi14 = somma(np.maximum(-dc, 0), 14)
    y["F8"] = banda(100 * div(su14 - gi14, np.where(su14 + gi14 > EPS * c, su14 + gi14, 0)), -20, 20)
    e13 = ema(c, 13); y["F9"] = segno((h - e13) + (l - e13), c)
    mx, mn = massimo(med, 10), minimo(med, 10); z = div(med - mn, mx - mn); fermo = np.isnan(z)
    f = fisher(np.nan_to_num(z, nan=0.5), fermo); y["F10"] = np.where(fermo, 0, segno(f - prima(f))).astype(np.int8)
    def roc(k): return c / prima(c, k) - 1
    X = wma(roc(14) + roc(11), 10); y["F11"] = segno(X - prima(X), 1e-3)
    Kt = sma(roc(10), 10) + 2 * sma(roc(15), 10) + 3 * sma(roc(20), 10) + 4 * sma(roc(30), 15); y["F12"] = segno(Kt - sma(Kt, 9), 1e-3)
    y["F13"] = segno(sma(div(c - o, h - l), 14))
    q = sma(np.where(np.isnan(dc), np.nan, (dc > 0).astype(float)), 12); y["F14"] = banda(q, 0.4 - EPS, 0.6 + EPS)
    y["R1a"] = ritorno(r14, 30, 70, 50); y["R1b"] = ritorno(rsi(2), 10, 90, 50)
    y["R2"] = ritorno(k3, 20, 80, 50)
    y["R3"] = ritorno(-100 * div(hh - c, hh - ll), -80, -20, -50)
    m20, d20 = sma(c, 20), dev(c, 20); alta, bassa = m20 + 2 * d20, m20 - 2 * d20; f = np.isnan(m20)
    y["R4"] = stato(c < bassa - EPS * c, c > alta + EPS * c, c > m20, c < m20, f)
    m50, d50 = sma(c, 50), dev(c, 50); y["R5"] = ritorno(div(c - m50, np.where(d50 > EPS * c, d50, 0)), -2, 2, 0)
    y["R6"] = ritorno(cci, -200, 200, 0)
    e20 = ema(c, 20); y["R7"] = ritorno(div(c - e20, atr), -2, 2, 0)
    rmn, rmx = minimo(r14, 14), massimo(r14, 14); y["R8"] = ritorno(div(r14 - rmn, rmx - rmn), 0.2, 0.8, 0.5)
    pos = div(c - l, h - l); y["R9"] = bit(np.nan_to_num(pos, nan=0.5) < 0.2, np.nan_to_num(pos, nan=0.5) > 0.8)
    basso = np.fmin(l, c1); pa = c - basso; tv = np.fmax(h, c1) - basso; pa[0] = tv[0] = np.nan
    a7, a14, a28 = (div(somma(pa, k), somma(tv, k)) for k in (7, 14, 28))
    y["R10"] = ritorno(100 * (4 * a7 + 2 * a14 + a28) / 7, 30, 70, 50)
    giu1 = c < c1; su1 = c > c1
    def tre(x): return x & np.r_[False, x[:-1]] & np.r_[False, False, x[:-2]]
    y["R11"] = bit(tre(giu1), tre(su1))
    y["R12"] = ritorno(div(prima(c, 11) - m20, atr), -1, 1, 0)
    y["A1"] = stato(c > alta + EPS * c, c < bassa - EPS * c, c < m20, c > m20, f)
    ka, kb = e20 + 2 * atr, e20 - 2 * atr
    y["A2"] = stato(c > ka, c < kb, c < e20, c > e20, np.isnan(ka))
    atr1 = prima(atr); y["A3"] = stato(dc > 1.5 * atr1, dc < -1.5 * atr1)
    g = h - l; stretta = g <= minimo(g, 7) + EPS * c; s1 = np.r_[False, stretta[:-1]]
    y["A4"] = validi(s1 & (c > prima(h)), s1 & (c < prima(l)), 3)
    comp = (alta < e20 + 1.5 * atr) & (bassa > e20 - 1.5 * atr); fine = np.r_[False, comp[:-1]] & ~comp
    y["A5"] = stato(fine & (c > m20 + EPS * c), fine & (c < m20 - EPS * c), c < m20, c > m20, f)
    larga = g > 2 * atr1; y["A6"] = validi(larga & (c > o), larga & (c < o), 3)
    y.update(figure(o, h, l, c))
    return np.stack([y[k] for k in NOMI]).astype(np.int8)


def figure(o, h, l, c) -> dict:
    n = len(c); b = np.abs(c - o); g = h - l; a = h - np.maximum(o, c); z = np.minimum(o, c) - l
    def p(x, k): return prima(x, k) if k else x
    verde, rossa = c > o, c < o
    def pk(x, k): return np.r_[np.zeros(k, bool), x[:-k]]
    def scese(lun): return p(c, lun) < p(c, lun + 3)
    def salite(lun): return p(c, lun) > p(c, lun + 3)
    o1, c1, o2, c2, b1 = p(o, 1), p(c, 1), p(o, 2), p(c, 2), p(b, 1)
    e = {}
    e["C1"] = (pk(rossa, 1) & verde & (o <= c1) & (c >= o1) & (b > b1), pk(verde, 1) & rossa & (o >= c1) & (c <= o1) & (b > b1))
    e["C2"] = ((g > 0) & (z >= 2 * b) & (a <= 0.25 * g) & scese(1), (g > 0) & (a >= 2 * b) & (z <= 0.25 * g) & salite(1))
    piena3 = b >= 0.5 * g
    tv = verde & piena3 & (g > 0); tr = rossa & piena3 & (g > 0)
    e["C3"] = (tv & pk(tv, 1) & pk(tv, 2) & (c > c1) & (c1 > c2), tr & pk(tr, 1) & pk(tr, 2) & (c < c1) & (c1 < c2))
    dentro = (p(h, 1) <= p(h, 2)) & (p(l, 1) >= p(l, 2))
    e["C4"] = (dentro & (c > p(h, 2)), dentro & (c < p(l, 2)))
    fuori = (h > p(h, 1)) & (l < p(l, 1))
    e["C5"] = (fuori & verde, fuori & rossa)
    larga = (b >= 0.5 * g) & (g > 0); piccola = b <= 0.3 * g
    e["C6"] = (pk(rossa & larga, 2) & pk(piccola, 1) & verde & (c > (o2 + c2) / 2) & scese(3),
               pk(verde & larga, 2) & pk(piccola, 1) & rossa & (c < (o2 + c2) / 2) & salite(3))
    quasi = (b >= 0.9 * g) & (g > 0)
    e["C7"] = (verde & quasi, rossa & quasi)
    e["C8"] = (pk(rossa & larga, 1) & verde & (o >= c1) & (c <= o1) & scese(2), pk(verde & larga, 1) & rossa & (o <= c1) & (c >= o1) & salite(2))
    meta = (o1 + c1) / 2
    e["C9"] = (pk(rossa, 1) & (o <= c1) & (c > meta) & (c < o1) & scese(2), pk(verde, 1) & (o >= c1) & (c < meta) & (c > o1) & salite(2))
    ind = b <= 0.1 * g
    e["C10"] = (ind & (c1 < c2) & (c2 < p(c, 3)) & (p(c, 3) < p(c, 4)), ind & (c1 > c2) & (c2 > p(c, 3)) & (p(c, 3) > p(c, 4)))
    return {k: validi(piu, meno, 3) for k, (piu, meno) in e.items()}


def lunghe(d: pd.DataFrame) -> np.ndarray:
    h, l, c = (d[k].to_numpy(float) for k in "hlc")
    g1 = segno(c - sma(c, 50), c); g2 = segno(sma(c, 10) - sma(c, 50), c); g3 = segno(ema(c, 12) - ema(c, 26), c)
    g4 = stato(c > prima(massimo(h, 20)), c < prima(minimo(l, 20)))
    return np.stack([g1, g2, g3, g4]).astype(np.int8)


def filtri(d: pd.DataFrame) -> np.ndarray:
    o, h, l, c = (d[k].to_numpy(float) for k in "ohlc")
    c1, tr, pdm, mdm = _comuni(o, h, l, c); atr = wil(tr, 14); ma = S(atr).rolling(100).median().to_numpy()
    wp, wm, wt = wil(pdm, 14), wil(mdm, 14), wil(tr, 14); di_p, di_m = div(wp, wt), div(wm, wt)
    dx = 100 * np.nan_to_num(div(np.abs(di_p - di_m), di_p + di_m)); dx[np.isnan(wp)] = np.nan; adx = wil(dx, 14)
    larg = div(4 * dev(c, 20), sma(c, 20)); q = S(larg).rolling(100).quantile(0.25).to_numpy()
    v = [atr > ma, atr < ma, adx > 25, adx < 20, larg <= q, (h - l) > 1.5 * prima(atr)]
    return np.stack(v).astype(np.int8)
