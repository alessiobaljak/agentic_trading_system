"""Revisione della prova 1, versione B: calendario e conto rifatti da zero, senza usare il codice della prova (nessun import da forex.ricerca).
  calendario giapponese scritto dalle leggi sulle feste, prezzi letti dai file, spese del listino, esame riscritto."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
R = Path("/home/user/agentic_trading_system/forex/ricerca")
T = pd.Timestamp; G1 = pd.Timedelta(days=1); MIN = pd.Timedelta(minutes=1)


def lunedi(a, m, n):                                                            # l'ennesimo lunedì del mese
    d = T(a, m, 1); return d + pd.Timedelta(days=(7 - d.dayofweek) % 7 + 7 * (n - 1))


@lru_cache(None)
def feste(a):
    """Le feste nazionali dell'anno secondo la legge giapponese del 1948 con le sue modifiche (tutte approvate prima dell'anno in cui valgono)."""
    eq = lambda k: int(k + 0.242194 * (a - 1980) - (a - 1980) // 4)             # equinozi: formula astronomica usata in Giappone, 1980-2099
    s = {T(a, 1, 1), lunedi(a, 1, 2), T(a, 2, 11), T(a, 3, eq(20.8431)), T(a, 4, 29), T(a, 5, 3), T(a, 5, 4), T(a, 5, 5), lunedi(a, 9, 3), T(a, 9, eq(23.2488)), T(a, 11, 3), T(a, 11, 23)}
    if a >= 2020: s.add(T(a, 2, 23))                                            # compleanno del nuovo imperatore (legge del 2017)
    if a <= 2018: s.add(T(a, 12, 23))
    if a == 2020: s |= {T(a, 7, 23), T(a, 7, 24), T(a, 8, 10)}                  # Olimpiadi: legge del giugno 2018
    elif a == 2021: s |= {T(a, 7, 22), T(a, 7, 23), T(a, 8, 8)}                 # Olimpiadi spostate: legge del novembre 2020
    else: s |= {lunedi(a, 7, 3), T(a, 8, 11), lunedi(a, 10, 2)}
    if a == 2019: s |= {T(a, 5, 1), T(a, 10, 22)}                               # incoronazione: legge del dicembre 2018
    for d in sorted(s):                                                         # una festa di domenica passa al primo giorno non festivo dopo
        if d.dayofweek == 6:
            e = d + G1
            while e in s: e += G1
            s.add(e)
    for d in list(s):                                                           # un giorno fra due feste è festa
        if d + 2 * G1 in s and d + G1 not in s and (d + G1).dayofweek != 6: s.add(d + G1)
    return frozenset(s)


def banca_aperta(g): return g.dayofweek < 5 and g not in feste(g.year) and (g.month, g.day) not in {(12, 31), (1, 1), (1, 2), (1, 3)}


def prima(g):
    while not banca_aperta(g): g -= G1
    return g


def scadenze(da=2016, a=2024):
    s = {}
    for m in pd.date_range(f"{da}-01-01", f"{a + 1}-01-01", freq="MS"):
        for k in (5, 10, 15, 20, 25): s.setdefault(prima(m + (k - 1) * G1), []).append(f"{k}")
        s.setdefault(prima(m + pd.offsets.MonthEnd(0)), []).append("fine")
    return {g: v for g, v in sorted(s.items()) if da <= g.year <= a}


def utc(g, ora): return g + pd.Timedelta(ora + ":00") - pd.Timedelta(hours=9)


@lru_cache(None)
def fxcm():
    d = pd.concat([pd.read_csv(f) for f in sorted((R / "dati/seconda/usdjpy").glob("20??_??.csv.gz")) if int(f.name[:4]) <= 2024])
    d.index = pd.to_datetime(d.pop("DateTime"), format="%m/%d/%Y %H:%M:%S.%f"); d = d.sort_index()
    return d[d.index < T("2025-01-01")].astype(float)                        # la settimana 27 del 2023 è un file vuoto


@lru_cache(None)
def hist(riempiti=False):
    f = [R / f"dati/minuti/USDJPY_{a}.parquet" for a in range(2016, 2025)] + ([R / "dati/riempiti/USDJPY_2023.parquet"] if riempiti else [])
    d = pd.concat([pd.read_parquet(x) for x in f]).astype(float).sort_index(); return d[~d.index.duplicated() & (d.index < T("2025-01-01"))]


def primo(indice, t, limite=None):
    """Posizione del primo minuto da t in poi; -1 se non c'è entro `limite` minuti."""
    i = indice.searchsorted(t)
    return -1 if i >= len(indice) or (limite is not None and indice[i] - t > limite * MIN) else i


@lru_cache(None)
def giorni_esame():
    g = pd.bdate_range("2016-01-01", "2024-12-31"); return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def serie(per_giorno: pd.Series):
    c = giorni_esame(); d = c[c.searchsorted(per_giorno.index)]
    return ((1 + per_giorno).groupby(d).prod() - 1).reindex(c, fill_value=0.0)


def voto(x, sharpes=None, n_versioni=None):
    """Esame riscritto: t di Newey e West a 20 ritardi, probabilità di Bailey e López de Prado. Con `n_versioni` la soglia usa la dispersione del puro caso."""
    v = np.asarray(x, float); n = len(v); u = v - v.mean(); g0 = u @ u / n; lr = g0 + sum(2 * (1 - k / 21) * (u[k:] @ u[:-k]) / n for k in range(1, 21))
    sh = v.mean() / v.std(ddof=1); eff = n if lr <= 0 else max(3, min(n, round(n * g0 / lr))); t = sh * math.sqrt(eff); z = 0.0
    N = n_versioni or len(sharpes or [0])
    if N > 1:
        sd = 1 / math.sqrt(n)
        if n_versioni is None:
            s = [q for q in sharpes if abs(q) * math.sqrt(n / 260) <= 3]; sd = np.std(s, ddof=1) / math.sqrt(260) if len(s) > 1 else sd
        z = sd * ((1 - 0.5772156649) * stats.norm.ppf(1 - 1 / N) + 0.5772156649 * stats.norm.ppf(1 - 1 / (N * math.e)))
    p = stats.norm.cdf((sh - z) * math.sqrt(eff - 1) / math.sqrt(1 - stats.skew(v) * sh + (stats.kurtosis(v) + 2) / 4 * sh ** 2))
    c = np.cumprod(1 + v); picco = np.maximum(1, np.maximum.accumulate(c)); y = ((1 + x).groupby(x.index.year).prod() - 1) * 100
    return dict(anno=(c[-1] ** (260 / n) - 1) * 100, discesa=(c / picco - 1).min() * 100, sharpe=sh * math.sqrt(260), t=t, p=p, anni=y.round(1).to_dict())


def breve(r): return f"{r['anno']:.2f}% l'anno, discesa {r['discesa']:.1f}%, Sharpe {r['sharpe']:.2f}, t {r['t']:.2f}, p {r['p']:.3f} | " + " ".join(f"{k}:{v:+.1f}" for k, v in r["anni"].items())
