"""Controllo 2 della prova 192: lo stato di 20 giorni a caso rifatto a mano, leggendo le righe con date precedenti a g
(per la V1 anche punteggio, prezzo delle 15:45 e movimento di oggi di g, noti prima della chiusura). Non usa le funzioni di prova.py ne' conto()."""
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente


def distanza_a_mano(z):
    z = z[(z.P1 * 1.01 <= 200) & z.V2.notna()]
    alti = z.sort_values("V2", ascending=False, kind="stable").head(25).V2.mean()
    bassi = z[~(z.giu < -0.07)].sort_values("V2", kind="stable").head(25).V2.mean()
    return alti - bassi


def a_mano(S, I, quanti=20, seme=192):
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").dropna()
    Z = pd.concat([prudente(pd.read_parquet(f)) for f in TAV.values()]); Z = Z[Z.g.isin(spy.g)]
    righe = {g: z for g, z in Z.groupby("g")}; cal = sorted(righe)
    dist = {g: distanza_a_mano(righe[g]) for g in cal}; mov = {g: righe[g].y.abs().mean() for g in cal}
    rng = np.random.default_rng(seme); err = []
    # 20 giorni: meta' dopo il riscaldamento e nel 2018-2024, il resto a caso fra tutti
    scelti = sorted(rng.choice(len(cal), quanti, replace=False))
    for i in scelti:
        g = cal[i]; prima = cal[:i]
        vix = []
        for f, a, b in (("p34_yahoo_VIX.csv", "1900-01-01", "2024-12-31"), ("chiuso_g1_yahoo_VIX.csv", "2025-01-01", "2100-01-01")):
            d = pd.read_csv(Q.DATI / f, usecols=["Date", "Close"], parse_dates=["Date"]); d = d[(d.Date >= a) & (d.Date <= b) & (d.Date < g)].dropna(); d = d[(d.Date < spy.g.min()) | d.Date.isin(spy.g)]; vix += list(d.Close)
        s0 = vix[-1] >= np.median(vix[-2520:])
        s1 = True if len(prima) < 252 else distanza_a_mano(righe[g]) >= np.median([dist[t] for t in prima[-252:]])
        con = [t for t in prima if not np.isnan(mov[t])]
        def m20(t): return np.mean([mov[u] for u in con if u < t][-20:]) if sum(u < t for u in con) >= 20 else np.nan
        ora = m20(g); storia = [m20(t) for t in prima[-252:]]
        s2 = True if len(prima) < 252 or np.isnan(storia).any() else ora >= np.median(storia)
        for v, s in (("V0", s0), ("V1", s1), ("V2", s2)):
            if bool(S[v][g]) != bool(s): err.append((str(g.date()), v, bool(s), bool(S[v][g])))
    return [str(cal[i].date()) for i in scelti], err
