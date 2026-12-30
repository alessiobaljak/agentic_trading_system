"""Motore del revisore per la prova 235 (scritto da zero, senza importare prova.py). Prezzi grezzi Alpaca + frazionamenti e dividendi di Yahoo."""
import math
from pathlib import Path
import numpy as np, pandas as pd
R = Path("/home/user/agentic_trading_system/stock/ricerca"); D = R / "dati" / "p235"
SEG = R / "prova_235" / "segnale.csv"
DTB3 = R / "dati"

def yahoo(cart, s): return pd.read_csv(Path(cart) / f"y_{s}.csv", parse_dates=["g"]).set_index("g")

def grezzi():
    a = pd.read_csv(D / "aste.csv.gz", parse_dates=["g"]); b = pd.read_csv(D / "barre_raw.csv.gz", parse_dates=["g"])
    return a, b

FRAZ = {"VIXY": {"2016-07-25": 1/5, "2017-07-17": 1/4, "2021-05-26": 1/4, "2023-06-23": 1/5, "2024-11-07": 1/4},
        "SVXY": {"2017-07-17": 2, "2018-09-18": 1/4, "2024-04-11": 2}, "SPY": {}}

def prezzi(cart, fonte="aste"):
    """Prezzi grezzi (non corretti) all'apertura e alla chiusura, quote-per-quota nei giorni di frazionamento, dividendi SPY."""
    a, b = grezzi(); ys = yahoo(cart, "SPY"); g = ys.loc["2016-01-01":"2024-12-31"].index
    A, C, K = {}, {}, {}
    for s in ("SPY", "VIXY", "SVXY"):
        aa = a[a.sim == s].set_index("g"); bb = b[b.sim == s].set_index("g")
        o = aa.ap.reindex(g) if fonte == "aste" else bb.o.reindex(g); c = aa.ch.reindex(g) if fonte == "aste" else bb.c.reindex(g)
        A[s] = o.fillna(bb.o.reindex(g)); C[s] = c.fillna(bb.c.reindex(g))
        k = pd.Series(1.0, index=g)
        for d, v in FRAZ[s].items(): k[pd.Timestamp(d)] = v
        K[s] = k
    C["SPY"] = ys.close.reindex(g)
    r = ys.adj / ys.close; dv = (ys.close.shift(1) * (1 - r.shift(1) / r)).reindex(g); dv[dv < 0.05] = 0
    return g, pd.DataFrame(A), pd.DataFrame(C), pd.DataFrame(K), dv

def spy_tenuto(cart, g, ap0):
    ys = yahoo(cart, "SPY"); x = ys.adj.pct_change().reindex(g); x.iloc[0] = ys.close[g[0]] / ap0 - 1; return x

def stato(g, seg=SEG):
    s = pd.read_csv(seg, parse_dates=["g"]).set_index("g").p < 0
    v = s.to_numpy(); idx = s.index
    return np.array([v[idx.searchsorted(x) - 1] for x in g])              # ultimo segnale di una seduta prima di x

def conto(g, A, C, K, dv, su, alto, basso, base=10_000.0, intere=True, quota_ieri=False, scarto=0.0, commissione=0.0043):
    """su = stato della sera prima; alto/basso = pesi SPY,VIXY,SVXY quando p<0 / p>=0. quota_ieri: quote decise con le chiusure della sera prima."""
    S = ["SPY", "VIXY", "SVXY"]; sc = np.zeros(3) + scarto; a, c, k = A[S].to_numpy(), C[S].to_numpy(), K[S].to_numpy()
    n = np.zeros(3); cassa = base; val = [base]; ord_ = 0; cmin = base
    for i in range(len(g)):
        n2 = n * k[i]
        if intere: cassa += float(((n2 - np.floor(n2 + 1e-9)) * a[i]).sum()); n = np.floor(n2 + 1e-9)
        else: n = n2
        cassa += n[0] * dv.iloc[i]
        if i == 0 or su[i] != su[i-1] or g[i].month != g[i-1].month:
            w = np.array(alto if su[i] else basso)
            if quota_ieri and i > 0: rif = c[i-1] / k[i]
            else: rif = a[i]
            v = cassa + float((n * rif).sum())
            m = w * v / (rif * (1 + sc) + commissione)
            if intere: m = np.floor(m)
            for j in np.argsort(m - n):
                d = m[j] - n[j]
                if d == 0: continue
                p = a[i, j] * (1 + sc[j] * np.sign(d))
                if d > 0 and intere and not quota_ieri: d = min(d, math.floor((cassa + 1e-9) / (p + commissione)))
                cassa -= d * p + abs(d) * commissione
                if d < 0: cassa -= 20.6e-6 * -d * p + min(0.000166 * -d, 8.3)
                n[j] += d; ord_ += 1
        cmin = min(cmin, cassa); val.append(cassa + float((n * c[i]).sum()))
    v = np.array(val); return pd.Series(v[1:] / v[:-1] - 1, index=g), ord_, cmin

def mis(x):
    e = np.r_[1, np.cumprod(1 + x.to_numpy())]; return dict(tot=100*(e[-1]-1), ann=100*(e[-1]**(252/len(x))-1), disc=100*(e/np.maximum.accumulate(e)-1).min(), sh=x.mean()/x.std()*252**.5)

def anni(x): return (100*((1+x).groupby(x.index.year).prod()-1))

def contanti(g):
    f = R / "dati" / "fred_DTB3.csv"; f = f if f.exists() else R / "dati" / "p61_fred_DTB3.csv"
    d = pd.read_csv(f); s = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").to_numpy(), index=pd.to_datetime(d.iloc[:, 0])).dropna()
    return pd.Series([s.iloc[s.index.searchsorted(x) - 1] / 25200 for x in g], index=g)

# --- probabilita', riscritte da zero -----------------------------------------------------------------------------------------
from scipy import stats
def nw(x, L=20):
    u = np.asarray(x) - np.mean(x); n = len(u); s0 = u @ u / n; s = s0 + 2 * sum((1 - k/(L+1)) * (u[k:] @ u[:-k]) / n for k in range(1, L+1))
    return max(3, int(round(n * s0 / s))), n
def psr(sr_a, n, x, sr0_a=0.0):
    sk, ku = stats.skew(x, bias=False), stats.kurtosis(x, bias=False) + 3; a, b = sr_a/252**.5, sr0_a/252**.5
    return float(stats.norm.cdf((a-b)*(n-1)**.5 / (1 - sk*a + (ku-1)/4*a*a)**.5))
def sh(x): return float(np.mean(x)/np.std(x, ddof=1)*252**.5)
def prob(serie, spy, c, v="V1"):
    """2a (Sharpe sopra quello dello SPY) e 2b (serie differenza con lo sconto di 3 versioni: soglia = massimo atteso)."""
    x = serie[v] - c; n, N = nw(x); a = psr(sh(x), n, x, sh(spy - c))
    d = {k: serie[k] - spy for k in serie}; y = d[v]; m, N = nw(y); vs = [sh(q) for q in d.values()]
    return a, m, vs, y
