"""Ricalcolo indipendente (non importa nulla del paper) delle linee 20, 50, 96, 116, 13 (+88, 56, 35, 153 segno). Uso: python3 ricalcola.py DATI"""
import sys, math, numpy as np, pandas as pd
D = sys.argv[1]; R = "/home/user/agentic_trading_system/stock"
P = pd.read_csv(f"{R}/paper/paper_60_61.csv", parse_dates=["data"])
def y(s): return pd.read_csv(f"{D}/y_{s}.csv", index_col="d", parse_dates=True)
S, IEF, QQQ = y("SPY"), y("IEF"), y("QQQ")
S, IEF, QQQ = [x[x.index <= "2026-12-24"] for x in (S, IEF, QQQ)]
T = lambda s: pd.Timestamp(s)
giorni = S.index[(S.index >= "2026-12-18")]
r = S.Adj.pct_change()
SEC = 20.60e-6
dtb = pd.read_csv(f"{D}/dtb3.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna()
def cassa(prima, g): return dtb[:prima].iloc[-1] / 100 / 360 * (g - prima).days
def confronta(nome, mio):
    p = P[(P.linea == nome) & (P.tipo == "giorno")].set_index("data").rendimento_netto
    print(f"\n== {nome}: mio {100*(np.prod(1+mio)-1):+.3f}%  paper {100*(np.prod(1+p)-1):+.3f}%  (giorni mio {len(mio)}, paper {len(p)})")
    for d in mio.index.union(p.index):
        a, b = mio.get(d, np.nan), p.get(d, np.nan)
        if not np.isfinite(a - b) or abs(a - b) > 2e-5: print(f"   {d.date()} mio {a:+.6f} paper {b:+.6f} diff pb {1e4*(a-b):+.2f}")
# 20: entra alla chiusura del 18/12 (costo), poi SPY
for nome, c in (("20-vigilia", 0.0002), ("50-VIX9D", 0.00015)):
    m = r.reindex(giorni).copy(); m.iloc[0] = -c; confronta(nome, m)
v9 = pd.read_csv(f"{D}/cboe_VIX9D.csv", parse_dates=["DATE"], index_col="DATE").CLOSE
v = pd.read_csv(f"{D}/cboe_VIX.csv", parse_dates=["DATE"], index_col="DATE").CLOSE
print("segnale 50 (1=SPY):", {str(d.date())[5:]: int(not v9[d] > v[d]) for d in S.index[S.index >= "2026-12-17"]})
# 56: ordine alla chiusura del 18/12
m = r.reindex(giorni).copy(); m.iloc[0] = -0.0001; confronta("56-incertezza", m)
# 96
vol = r.rolling(21).std()
for d in ("2026-12-17", "2026-12-18"):
    prec = vol[:d].iloc[-1001:-1].dropna(); print("96:", d, f"vol {vol[d]:.4f} soglia80 {prec.quantile(.8):.4f} n={len(prec)}")
m = pd.Series({g: cassa(a, g) for a, g in zip(giorni[:-1], giorni[1:]) if a <= dtb.index[-1]}); m = m[m.index <= "2026-12-23"]
confronta("96-volatilità", m); confronta("88-IEF-fine-mese", m)
print("   DTB3 fino al", dtb.index[-1].date(), "-> 24/12 mancante anche nel paper")
# 116
x = pd.read_csv(f"{D}/dix.csv", parse_dates=["date"], index_col="date")
q = {}
for i in range(len(x)):
    if x.index[i] < T("2026-12-17") or x.index[i] > T("2026-12-24"): continue
    old = x.iloc[i-504:i]; d50 = x.dix.iloc[i] > old.dix.quantile(.5); g20 = x.gex.iloc[i] < old.gex.quantile(.2)
    q[x.index[i]] = 0.5 if g20 else (1.25 if d50 else 1.0)
    print(f"116: DIX del {x.index[i].date()} -> quota {q[x.index[i]]} (dix {x.dix.iloc[i]:.3f} med {old.dix.median():.3f}, gex<p20 {g20})")
g = S.index[S.index >= "2026-12-21"]; idx = S.index
adjO = S.Open * S.Adj / S.Close
E, quota_q, contanti, m = 100.0, 0.0, 100.0, {}
for k, d in enumerate(g):
    w = q[idx[idx.get_loc(d) - 2]]
    Eprec = E; prima = idx[idx.get_loc(d) - 1]
    if k: contanti += contanti * (cassa(prima, d) if contanti > 0 else 0.03 / 360 * (d - prima).days)
    Eo = contanti + quota_q * adjO[d]
    if k == 0 or abs(w - quota_w) > 1e-9:
        dq = w * Eo / adjO[d] - quota_q
        costo = abs(dq) * adjO[d] * 0.0002 + max(-dq, 0) * adjO[d] * SEC
        contanti -= dq * adjO[d] + costo; quota_q += dq
    quota_w = w
    E = contanti + quota_q * S.Adj[d]; m[d] = E / Eprec - 1
m = pd.Series(m); confronta("116-DIX-GEX", m)
# 35, 153
ibs = (S.Close * 0 + 0)
qq = pd.read_csv(f"{D}/y_QQQ.csv", index_col="d")
print("153 = SPY dal 23/12:", f"{100*(S.Adj['2026-12-24']/S.Adj['2026-12-23']-1):+.3f}%")
# 13
b = pd.read_csv(f"{D}/a_13.csv.gz", keep_default_na=False)
b["d"] = pd.to_datetime(b.t).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
cal = S.index[S.index >= "2025-06-01"]
O, C, V = [b.pivot_table(index="d", columns="s", values=k).reindex(cal) for k in ("o", "c", "v")]
notte = O.where(O > 0) / C.shift(1) - 1
segn = notte.rolling(252, min_periods=math.ceil(.9*252)).mean()
storia = C.notna().cumsum(); scambi = (C*V).rolling(60, min_periods=30).median()
el = (C >= 5) & (storia >= 60) & C.notna()
ca = pd.read_csv(f"{R}/ricerca/prova_013/risultati/costi_asta.csv")
ca = ca[(ca.statistica == "C_posizioni") & (ca.periodo == "tutti")].set_index(["gruppo", "asta"]).valore.clip(lower=0)
m, pos = {}, {}
for i, d in enumerate(cal[:-1]):
    if d < T("2026-12-18"): continue
    ok = el.loc[d] & segn.loc[d].notna(); s = segn.loc[d][ok]
    lun = s.sort_values(ascending=False, kind="stable").index[:50]; cor = s.sort_values(kind="stable").index[:50]
    top = set(scambi.loc[d][el.loc[d]].sort_values(ascending=False).index[:100])
    g = cal[i+1]; n = notte.loc[g]
    lordo = .01 * (n[lun].fillna(0).sum() - n[cor].fillna(0).sum())
    costo = .01 * sum(ca[("top100" if t in top else "altre"), "ch"] + ca[("top100" if t in top else "altre"), "ap"] for t in list(lun)+list(cor))
    m[g] = lordo - costo - SEC - .03/365*(g-d).days*.5
    pos[g] = (lun, cor, n)
m = pd.Series(m); confronta("13-notte", m)
print("   leva 2:", f"{100*(np.prod(1+2*m)-1):+.3f}%", "| titoli eleggibili ultimo giorno", int(el.iloc[-1].sum()))
for g, (l, c, n) in pos.items():
    x = pd.concat([n[l], -n[c]]); print(f"   {g.date()} mancanti {int(x.isna().sum())}; peggiori", {k: round(float(v)*100, 1) for k, v in x.sort_values().head(3).items()}, "migliori", {k: round(float(v)*100,1) for k,v in x.sort_values().tail(2).items()})
# riferimenti SPY
for a in ("2026-12-15", "2026-12-17", "2026-12-18", "2026-12-21"):
    print("SPY da chiusura", a, f"rettificato {100*(S.Adj.iloc[-1]/S.Adj[a]-1):+.3f}% solo prezzo {100*(S.Close.iloc[-1]/S.Close[a]-1):+.3f}%")
