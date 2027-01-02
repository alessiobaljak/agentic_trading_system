"""Banco di prova veloce per regole «all'ora X contro il movimento della finestra»: posizioni per coppia, leva massima, spese vere, interessi della notte; anni, t robusto, t senza i 5 giorni migliori."""
from __future__ import annotations
from functools import lru_cache
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.esame import giorni_efficaci
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI
from forex.ricerca.prova_084.base import TMP, riassunto
from forex.ricerca.prova_084.esplora2 import G, loc
from forex.ricerca.prova_084.esplora4 import idx, prendi, E, C, D, S, GG, ANNI

H8 = PRINCIPALI + INCROCI; NORD = [c for c in SCANDINAVE if "DKK" not in c]; EMER = [c for c in EMERGENTI if "TRY" not in c]; TUTTI = H8 + NORD + EMER
JT = lambda cc: [TUTTE.index(c) for c in cc]


@lru_cache(None)
def notti(cc, lato): return np.stack([spese.notte(c, GG, lato) for c in cc], 1)


@lru_cache(None)
def off(nome): return riassunto(nome, G, range(2016, 2021))


def zeta(ia, i0, J, giorni=60):
    r = prendi(C, i0, J) - prendi(C, ia, J); v = np.sqrt(pd.DataFrame(r ** 2).rolling(giorni, min_periods=20).mean().shift(1).to_numpy()); return r / v, r


def conta(nome, col, ia, i0):
    v = off(nome)[col].fillna(0).cumsum().to_numpy(); ok = np.isfinite(ia) & np.isfinite(i0); a, b = (np.where(ok, x, 0).astype(int) for x in (ia, i0)); return np.where(ok, v[b] - v[a], np.nan)


def rel(x, n=60):
    s = pd.Series(np.asarray(x, float)); b = s.shift(1).rolling(n, min_periods=20); return ((s - b.mean()) / b.std()).to_numpy()


def conto(p, i0, i1, cc, n_notti=1, leva=5.0, mult=1.0):
    """p[giorno, coppia] in quote del conto (già con il verso). Restituisce netto, lordo, spese al giorno, esposizione."""
    J = JT(cc); y = np.exp(prendi(E, i1, J) - prendi(E, i0, J)) - 1; cst = np.where(p > 0, prendi(D, i0, J), prendi(D, i1, J)) * mult + prendi(S, i0, J) + prendi(S, i1, J); va = np.isfinite(y) & np.isfinite(p) & np.isfinite(cst)
    p = np.where(va, p, 0); tot = np.abs(p).sum(1); p = p * np.minimum(1, leva / np.maximum(tot, 1e-12))[:, None]; g = (p * np.where(va, y, 0)).sum(1); c = (np.abs(p) * np.where(va, cst, 0)).sum(1)
    for k in range(n_notti): a, b = np.roll(notti(tuple(cc), 1), -k, 0), np.roll(notti(tuple(cc), -1), -k, 0); c -= (np.where(p > 0, a, b) * np.abs(p)).sum(1)
    return g - c, g, c, np.abs(p).sum(1)


def misura(x, g=None, c=None, e=None):
    n = giorni_efficaci(x); t = x.mean() / x.std() * np.sqrt(n); o = np.sort(x)[::-1]; y = x.copy(); y[np.argsort(-x)[:5]] = 0; k = np.cumprod(1 + x); k = np.concatenate([[1], k])
    d = {"t": round(t, 2), "t-5": round(y.mean() / y.std() * np.sqrt(n), 2), "anno%": round(100 * x.sum() / 5, 1), "disc%": round(100 * (k / np.maximum.accumulate(k) - 1).min(), 1), "anni": [round(100 * x[ANNI == a].sum(), 1) for a in range(2016, 2021)]}
    if e is not None: d |= {"giorni": int((e > 0).sum()), "lev": round(e[e > 0].mean(), 2), "pb": round(1e4 * g.sum() / e.sum(), 1), "sp": round(1e4 * c.sum() / e.sum(), 1)}
    return d


_lo = G.tz_localize("UTC").tz_convert("Europe/London"); _LM = pd.DataFrame({"i": np.arange(len(G)), "g": pd.DatetimeIndex(_lo.date), "m": _lo.hour * 60 + _lo.minute}).pivot_table(index="g", columns="m", values="i")


def idl(ora, piu=0):
    """indice dell'ora di Londra nella stessa data di GG (data di Londra = data del giorno di scambio, per le ore 0-21); piu = giorni di scambio dopo."""
    x = _LM[int(round(ora * 60))].reindex(GG); return x.shift(-piu).to_numpy()
