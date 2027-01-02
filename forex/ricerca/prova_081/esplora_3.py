"""Prova 081, terzo giro: chi muove chi il giorno dopo. Ogni dato (borse, petrolio, oro, titoli, altre valute) contro il rendimento dopo di ogni valuta, a metà anni."""
import sys
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, CAL, prezzi
ora = int(sys.argv[1]) if len(sys.argv) > 1 else 11
p = prezzi(ora); e = lab.mercato(ora)["avanti"]; A = {1: e, 3: e[::-1].rolling(3).sum()[::-1], 10: e[::-1].rolling(10).sum()[::-1]}
S = {}
for k in (1, 3, 5, 10, 21, 63):
    for n in ("SPXUSD", "BCOUSD", "XAUUSD"): x = sg.materie(n, ora); S[f"{n}_{k}"] = x - x.shift(k)
    for v in ("USD", "EUR", "JPY", "MXN", "ZAR"): S[f"borsa_{v}_{k}"] = sg.borse()[v] - sg.borse()[v].shift(k)
    for v in ("USD", "EUR", "GBP", "AUD", "JPY"): S[f"dueanni_{v}_{k}"] = sg.due_anni()[v] - sg.due_anni()[v].shift(k)
    S[f"dollaro_{k}"] = -(p[G10] - p[G10].shift(k)).mean(axis=1)
    for v in ("EUR", "JPY", "AUD", "MXN", "TRY", "ZAR", "SGD", "GBP", "CHF"): S[f"{v}_{k}"] = (p - p.shift(k))[v]
vix = (sg.materie("SPXUSD", ora).diff() ** 2).ewm(halflife=5).mean() ** .5; S["paura"] = vix; S["paura_camb5"] = vix - vix.shift(5)
vfx = (p[G10].diff() ** 2).mean(axis=1).ewm(halflife=10).mean() ** .5; S["nervi_fx"] = vfx; S["nervi_camb"] = vfx - vfx.shift(10)
R = []
for n, s in S.items():
    s = s.reindex(CAL); s = (s / s.rolling(250, min_periods=60).std()).clip(-3, 3)
    for h, a in A.items():
        tgt = a.copy(); tgt["DOLLARO"] = -a[G10].mean(axis=1)
        for v in G10: tgt[v + "_rel"] = a[v] - a[G10].mean(axis=1)
        for v in tgt:
            y = tgt[v] / tgt[v].rolling(120, min_periods=20).std().shift(h).bfill(); m = s.notna() & y.notna()
            f = lambda q: np.corrcoef(s[q], y[q])[0, 1] * np.sqrt(q.sum() / h) if q.sum() > 50 else 0
            R.append((n, h, v, f(m), f(m & (m.index < "2018-07-01")), f(m & (m.index >= "2018-07-01"))))
d = pd.DataFrame(R, columns=["dato", "giorni", "valuta", "t", "t1", "t2"]); d.to_csv(f"/home/user/agentic_trading_system/forex/ricerca/dati/p081/esplora_3_{ora}.csv", index=False)
print("casi", len(d), "con |t|>3:", (d.t.abs() > 3).sum(), "attesi", round(len(d) * .0027, 1)); d["min"] = np.where(np.sign(d.t1) == np.sign(d.t2), np.minimum(d.t1.abs(), d.t2.abs()), 0)
for h in A: print(d[d.giorni == h].sort_values("min", ascending=False).head(18).round(2).to_string())
g = d.assign(a=d.t.abs() > 2).groupby("dato").a.mean().sort_values(ascending=False); print((g.head(25) * 100).round(1).to_string())
