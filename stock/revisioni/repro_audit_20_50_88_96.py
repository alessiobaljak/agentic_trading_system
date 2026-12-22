"""Audit: 20, 50, 88, 96 rifatte da zero (prezzi scaricati adesso da Yahoo e Cboe), senza usare il codice delle prove."""
import io, numpy as np, pandas as pd, requests, yfinance as yf
def y(s):
    d = yf.Ticker(s).history(start="2010-01-01", end="2026-12-12", auto_adjust=True); d.index = d.index.tz_localize(None).normalize(); return d
spy, ief = y("SPY"), y("IEF")
def cboe(s):
    t = requests.get(f"https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv", timeout=60).text
    d = pd.read_csv(io.StringIO(t)); d.columns = [c.strip().upper() for c in d.columns]; d.index = pd.to_datetime(d.iloc[:, 0]); return pd.to_numeric(d["CLOSE"] if "CLOSE" in d else d.iloc[:, -1], errors="coerce")
cal = spy.index; r = spy.Close.pct_change(); C = 0.0001
out = {}
# 50: dentro dalla chiusura di t se VIX9D(t-1) <= VIX(t-1)
a, b = cboe("VIX9D").reindex(cal).ffill(limit=5), cboe("VIX").reindex(cal).ffill(limit=5)
seg = (~(a > b)).astype(float)
for nome, lag in (("50 segnale t, tenuta da t+1", 2), ("50 segnale t, tenuta da t", 1)):
    p = seg.shift(lag); out[nome] = p * r - p.diff().abs() * 0.0002
# 96: fine mese, volatilita' 21 giorni contro 80 percentile delle 1000 prima, due giorni di fila, ordine all'apertura dopo
vol = r.rolling(21).std(); fm = [g[-1] for _, g in pd.Series(range(len(cal)), index=cal).groupby([cal.year, cal.month])]
fm = [int(x.iloc[-1]) if hasattr(x, "iloc") else int(x) for x in fm]; peso = np.full(len(cal), np.nan); cur = 0.0; pos = np.zeros(len(cal))
stato = {}
for i in fm:
    if i >= 1022 and i + 1 < len(cal) or i == len(cal) - 1 and False:
        s = np.percentile(vol.iloc[i-1000:i], 80); stato[i] = (vol.iloc[i-1] > s, vol.iloc[i] > s)
for t in range(len(cal)):
    if t - 1 in stato:
        u, v = stato[t-1]
        if u == v: cur = 0.0 if v else 1.0
    pos[t] = cur
pv = np.r_[0, pos[:-1]]; notte = spy.Open / spy.Close.shift(1) - 1; gio = spy.Close / spy.Open - 1
out["96"] = pd.Series(pv * notte + pos * gio - np.abs(pos - pv) * 0.0002, index=cal)
cont = None
# 88: IEF dalla chiusura di T-3 alla chiusura di T0
ri = ief.Close.reindex(cal).pct_change(); p = pd.Series(0.0, index=cal)
for i in fm:
    if i < len(cal) - 1 or cal[i].month != 12: p.iloc[max(i-2, 0):i+1] = 1
out["88"] = p * ri - (p.diff().abs().fillna(0)) * 0.0002
# 20: vigilia = ultimo giorno di borsa prima di un giorno feriale senza borsa; dentro da -5 a +5, niente finestre sovrapposte
feriali = pd.bdate_range(cal[0], cal[-1]); chiusi = [g for g in feriali if g not in cal and g != pd.Timestamp("2012-10-30")]
vig = sorted({cal.searchsorted(g) - 1 for g in chiusi}); p = pd.Series(0.0, index=cal); fine = -1
for v in vig:
    e, u = v - 5, v + 5
    if e < fine or e < 0 or cal[e] < pd.Timestamp("2016-01-01"): continue
    p.iloc[e+1:min(u, len(cal)-1)+1] = 1; fine = u
out["20"] = p * r - 0.0002 * (p.diff().abs().fillna(0))
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_120.serie import S20, leggi
from stock.ricerca.chiuso_g1 import contanti
c = contanti(cal)
out["96"] = out["96"] + c * (1 - (pv + pos) / 2)
def ann(x): return ((1 + x).prod() ** (252 / len(x)) - 1) * 100
def dd(x): e = (1 + x).cumprod(); return (e / e.cummax().clip(lower=1) - 1).min() * 100
print("SPY 2016-2024 %.1f, dal 2025 %.1f" % (ann(r["2016":"2024"]), ann(r["2025":])))
for k, x in out.items():
    n = int(k[:2]); s = leggi(S20[n][0], S20[n][1]).dropna(); s.index = pd.to_datetime(s.index); s = s["2016":"2024"]
    j = s.index.intersection(x["2016":"2024"].index); z = x.loc[j].fillna(0)
    print(f"{k:32s} da zero {ann(z):6.2f}% dd {dd(z):6.1f} | salvata {ann(s.loc[j]):6.2f}% dd {dd(s.loc[j]):6.1f} | corr {np.corrcoef(z, s.loc[j])[0,1]:.4f} giorni diversi >0,1%: {int(((z - s.loc[j]).abs() > .001).sum())} su {len(j)} | dal 2025 da zero {ann(x['2025':].fillna(0)):.1f}%")
