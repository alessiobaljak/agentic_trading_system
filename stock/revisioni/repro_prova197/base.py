"""Revisione della prova 197: motore del revisore, scritto da zero (non importa niente dalle prove). Una notte alla volta, a mano.
Lettura: tavole salvate dalla 176. Uso: from base import *"""
import math
import numpy as np, pandas as pd
from scipy import stats
D = "/home/user/agentic_trading_system/stock/ricerca/dati/"
FILE = {"sviluppo": D + "p176d/tavola.parquet", "chiuso": D + "p176x/tavola_completo.parquet"}
SEC, PRESTITO, SSR = 0.0000206, 0.03, -0.07


def tasso(cal, vero=False):
    """Buoni del Tesoro a 3 mesi del giorno prima. vero=True: anche i tassi del 2025-2026 (la prova li tiene fermi a fine 2024)."""
    f = [D + "p61_fred_DTB3.csv"] + ([D + "chiuso_fred_DTB3.csv"] if vero else [])
    s = pd.concat([pd.read_csv(x, header=0, names=["d", "t"]) for x in f]); s["d"] = pd.to_datetime(s.d); s["t"] = pd.to_numeric(s.t, errors="coerce")
    s = s.dropna().drop_duplicates("d", keep="last").set_index("d").t.sort_index()
    if not vero: s = s[s.index <= "2024-12-31"]
    return np.array([(s[s.index < g].iloc[-1]) / 100 / 252 for g in cal])


def leggi(et, prudente=True):
    Z = pd.read_parquet(FILE[et]).reset_index(drop=True)
    spy = pd.concat([pd.read_parquet(D + f"p172_{e}.parquet", columns=["g", "spy_cc"]).dropna().drop_duplicates("g") for e in FILE]).drop_duplicates("g").set_index("g").spy_cc
    Z["y0"], Z["ch0"] = Z.y, Z.ch
    if prudente:
        lk = (Z.sim == "LK") | Z.sim.str.startswith("LK~"); Z.loc[lk & (Z.g == "2020-04-06"), "y"] = -.43
        male = ~((Z.ch / Z.P1 - 1).abs() <= .15); Z.loc[male, "ch"] = Z.P1[male]
        med = Z.groupby("g").V2.transform("median"); lontano = (Z.y - Z.yb).abs() > .05; alto = Z.V2 > med
        Z.loc[lontano & alto, "y"] = np.fmin(Z.y, Z.yb)[lontano & alto]; Z.loc[lontano & ~alto, "y"] = np.fmax(Z.y, Z.yb)[lontano & ~alto]; Z["lontano"] = lontano
    g = pd.DatetimeIndex(np.sort(Z.g.unique())); w = spy.reindex(g).dropna(); Z = Z[Z.g.isin(w.index)].sort_values("g", kind="stable").reset_index(drop=True)
    return Z, w


def scelta(Z, n, K=3e4, netto=False, az=.0043, L=1.0, punti="V2", ssr=SSR, ammessi_corti=None):
    """Indici e lato delle posizioni, notte per notte."""
    parte = K * L / 2 / n; ok = ((Z.P1 * 1.01 <= parte) & Z[punti].notna()).to_numpy(); S = Z[punti].to_numpy(); P = Z.P1.to_numpy(); c = 2 * az / P if netto else 0 * P
    corto = ~(Z.giu.to_numpy() < ssr)
    if ammessi_corti is not None: corto = corto & ammessi_corti
    g = Z.g.to_numpy(); tagli = np.flatnonzero(np.r_[True, g[1:] != g[:-1], True]); I, La = [], []
    for a, b in zip(tagli[:-1], tagli[1:]):
        j = np.arange(a, b)[ok[a:b]]
        if len(j) < 2 * n + 20: continue
        lu = j[np.argsort(-(S[j] - c[j]), kind="stable")[:n]]; m = j[corto[j]]; co = m[np.argsort(S[m] + c[m], kind="stable")[:n]]
        co = co[~np.isin(co, lu)]; I += [lu, co]; La += [np.ones(len(lu)), -np.ones(len(co))]
    f = Z.loc[np.concatenate(I)].copy(); f["lato"] = np.concatenate(La); return f


def conto(Z, f, n, K=3e4, az=.0043, L=1.0, entra=1e-4, esce=1e-4, prestito=PRESTITO, c=None, y="y"):
    """Dollari guadagnati per posizione e rendimento della notte sul conto."""
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); q = np.floor(K * L / 2 / n / (f.P1 * 1.01)); val = q * f.ch; pr = np.broadcast_to(prestito, len(f))
    f = f.assign(q=q, val=val); f["lordo"] = val * f.lato * f[y].fillna(0)
    f["spese"] = val * (SEC + entra + esce) + 2 * az * q + np.where(f.lato < 0, val * pr / 360 * f.giorni, 0); f["pl"] = f.lordo - f.spese
    c = tasso(cal) if c is None else c
    return pd.Series(f.groupby("g").pl.sum().reindex(cal).fillna(0).to_numpy() / K + c * max(0, 1 - L / 2), index=cal), f


def ann(x): return 100 * (np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)
def dis(x): e = np.cumprod(1 + np.asarray(x)); return 100 * (e / np.maximum(np.maximum.accumulate(e), 1) - 1).min()
def anni(x): return {int(a): round(float(100 * (np.prod(1 + s) - 1)), 1) for a, s in x.groupby(x.index.year)}
def shp(x): return np.mean(x) / np.std(x, ddof=1) * 252 ** .5
def tt(x): return np.mean(x) / np.std(x, ddof=1) * len(x) ** .5


def nw(x, k=20):
    u = np.asarray(x) - np.mean(x); n = len(u); s = u @ u / n
    for j in range(1, k + 1): s += 2 * (1 - j / (k + 1)) * (u[j:] @ u[:-j]) / n
    return s


def prob(x, soglia_annua, tetto=True):
    """Probabilita' che lo Sharpe vero stia sopra la soglia (annua); giorni efficaci alla Newey-West con 20 ritardi."""
    x = np.asarray(x); r = np.var(x) / nw(x); ne = max(3, round(len(x) * r)); ne = min(ne, len(x)) if tetto else ne
    s = np.mean(x) / np.std(x, ddof=1); a = pd.Series(x).skew(); k = pd.Series(x).kurt() + 3
    return stats.norm.cdf((s - soglia_annua / 252 ** .5) * math.sqrt(ne - 1) / math.sqrt(1 - a * s + (k - 1) / 4 * s * s)), ne


def atteso_massimo(sd, N):
    e = 0.5772156649; return sd * ((1 - e) * stats.norm.ppf(1 - 1 / N) + e * stats.norm.ppf(1 - 1 / (N * math.e)))


def riga(x): return f"{ann(x):6.2f}% dis {dis(x):7.2f}% Sharpe {shp(x):5.2f}"
