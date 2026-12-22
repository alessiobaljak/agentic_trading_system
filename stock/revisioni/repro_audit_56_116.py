import numpy as np, pandas as pd, yfinance as yf, requests, io, sys
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_120.serie import S20, leggi
from stock.ricerca.chiuso_g1 import contanti
s = yf.Ticker("SPY").history(start="2010-01-01", end="2026-12-12", auto_adjust=True); s.index = s.index.tz_localize(None).normalize()
cal = s.index; r = s.Close.pct_change()
an = lambda x: ((1 + x).prod() ** (252 / len(x)) - 1) * 100
def confronta(k, x):
    v = leggi(S20[k][0], S20[k][1]).dropna(); v.index = pd.to_datetime(v.index); v = v["2016":"2024"]; z = x.loc[v.index].fillna(0)
    print(k, "da zero %.2f%% salvata %.2f%% corr %.4f giorni diversi >0,1%%: %d su %d | dal 2025 da zero %.1f%%" % (an(z), an(v), np.corrcoef(z, v)[0, 1], ((z - v).abs() > .001).sum(), len(v), an(x["2025":].fillna(0))))
# 56, regola V4
e = pd.read_csv(io.StringIO(requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD&cosd=2012-01-01", timeout=60).text)); e.columns = ["d", "v"]
e = pd.to_numeric(e.v, errors="coerce").set_axis(pd.to_datetime(e.d)); e5 = np.log(e.rolling(5).mean())
gio = pd.date_range("2012-01-12", cal[-1], freq="W-THU"); w = e5.reindex(gio); z = (w - w.rolling(156).mean()) / w.rolling(156).std(); dz = z - z.shift(4)
p = pd.Series(np.nan, index=cal)
for g in gio:
    if np.isnan(dz[g]): continue
    i = cal.searchsorted(g + pd.Timedelta(days=1), side="right") - 1     # venerdi', o ultimo giorno aperto prima
    if i >= 0: p.iloc[i] = 0.0 if dz[g] > 1 else 1.0
p = p.ffill().fillna(0); p[:"2015-12-31"] = np.where(cal[cal <= "2015-12-31"] < pd.Timestamp("2000-01-01"), 1, p[:"2015-12-31"])
confronta(56, p.shift(1) * r - p.diff().abs().shift(1).fillna(0) * 0.0001)
# 116, regola V5: decide con DIX e GEX del giorno t, ordine all'apertura di t+2
d = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_116/dati/DIX_raw.csv"); d.index = pd.to_datetime(d.iloc[:, 0]); d = d.reindex(cal)
def perc(x, q): return x.shift(1).rolling(504, min_periods=450).quantile(q)
g20 = d["gex"] < perc(d["gex"], .2); d50 = d["dix"] > perc(d["dix"], .5)
q = pd.Series(np.where(g20, .5, np.where(d50, 1.25, 1.0)), index=cal).shift(2); qv = q.shift(1)
notte, giorno = s.Open / s.Close.shift(1) - 1, s.Close / s.Open - 1; c = contanti(cal); m = (q + qv) / 2
confronta(116, qv * notte + q * giorno + (1 - m).clip(lower=0) * c - (m - 1).clip(lower=0) * .03 / 252 - (q - qv).abs() * .0002)
