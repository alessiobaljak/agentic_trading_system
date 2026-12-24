"""Prova 160, controllo di lunga durata: prezzi di opzioni calcolati (Black e Scholes) sullo SPY vero al minuto, 2016-2024. Informazione, non decide.
Uso: python3 -m stock.ricerca.prova_160.lunga_durata"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
from stock.ricerca.prova_160 import motore as M, prova as P
from stock.ricerca.prova_164.prova import minuti
RIS = Path(__file__).with_name("risultati"); D = Path(__file__).resolve().parents[1] / "dati"


def bs(t, s, k, sg, T):
    v = np.maximum(sg * np.sqrt(np.maximum(T, 1e-9)), 1e-6); d1 = np.log(s / k) / v + v / 2; c = s * norm.cdf(d1) - k * norm.cdf(d1 - v); return c if t == "C" else c - s + k


def vix9():
    f = next(x for x in sorted(D.glob("*VIX9D*"))); d = pd.read_csv(f); c0 = d.columns[0]; d[c0] = pd.to_datetime(d[c0]); col = [c for c in d.columns if "lose" in c or "CLOSE" in c][-1]; return d.set_index(c0)[col].astype(float) / 100


def gioca(C, vix, rapp, v):
    st, ora, k, stop, presa = v; m = P.ORE[ora]; i = m - 570; out = {}
    for g, s in C.iterrows():
        s = s.to_numpy()
        if np.isnan(s).any() or not np.isfinite(vix.get(g, np.nan)): continue
        T = (960 - np.arange(570, 960)) / 390 / 252; sg = vix[g] * rapp; a = round(s[i]); mv = bs("C", s[i], a, sg, T[i]) + bs("P", s[i], a, sg, T[i])
        G = M.gambe(st, s[i], k * mv, 5); val = sum(-z * bs(t, s[i:381], kk, sg, T[i:381]) for t, kk, z in G); lati = 2 if st == "IC" else 1; pr = val[0] - 2 * lati * .01
        if pr <= .02: continue
        h = np.zeros(len(val) - 2, bool)
        if stop: h |= val[1:-1] >= stop * val[0]
        if presa: h |= val[1:-1] <= presa * val[0]
        j = min(int(np.argmax(h)) + 2, len(val) - 1) if h.any() else len(val) - 1
        out[g] = M.contratti(5, pr) * (100 * (pr - np.clip(val[j], 0, 5) - 2 * lati * .01) - 4 * lati * M.TASSA)
    return pd.Series(out)


if __name__ == "__main__":
    C = minuti("SPY")["Close"].ffill(axis=1).bfill(axis=1); vix = vix9().shift(1).reindex(C.index).ffill()
    p, f = M.spy_minuti(); R = {}
    for ora in ("9:45", "10:30"):
        m = P.ORE[ora]; r = []
        for g in p.index[p.index <= "2024-12-31"]:
            fl = M.CART / "SPY" / f"A_{g:%Y-%m-%d}.parquet"
            if f[g] != 960 or not fl.exists(): continue
            q = M.Giorno(fl, p.loc[g].to_numpy()); s = p.loc[g, m]; r.append(q.mossa(m) / (0.798 * s * vix[g] * np.sqrt((960 - m) / 390 / 252)))
        R[ora] = float(np.nanmedian(r))
    print("rapporto oscillazione delle opzioni a zero giorni / VIX9D di ieri:", R)
    for n, v in {"V0": P.V0, "V1": ("CS", "9:45", 1.3, None, None), "PS 9:45 senza stop": ("PS", "9:45", 1.3, None, None)}.items():
        x = gioca(C, vix, R[v[1]], v); a = x.groupby(x.index.year); print(n, "media $", round(x.mean(), 2), "t", round(x.mean() / x.std() * len(x) ** .5, 2), "giorni buoni", round(100 * (x > 0).mean(), 1), "peggiore", round(x.min()), "| per anno:", a.sum().round().astype(int).to_dict())
