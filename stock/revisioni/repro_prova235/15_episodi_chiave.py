"""Passo 15: quanto sono al limite gli episodi migliori, quali modi di stimare li prendono, e il 2007-2024 insieme. Uso: python3 15_episodi_chiave.py <yahoo> <stime>"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import motore as m, pandas as pd, numpy as np
Y, ST = sys.argv[1], Path(sys.argv[2]); g, A, C, K, dv = m.prezzi(Y); su = m.stato(g); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0]); seg = pd.read_csv(m.SEG, parse_dates=["g"]).set_index("g")
for a, b in (("2024-07-24", "2024-08-05"), ("2020-02-21", "2020-03-17"), ("2018-01-31", "2018-02-07")):
    q = seg.loc[a:b, ["h", "F", "VIX", "previsione", "p"]].round(2); q["VIXY ap"] = A.VIXY.shift(-1).reindex(q.index).round(2); q["VIXY ap/ch prima %"] = (100 * (A.VIXY * 1 / (C.VIXY.shift(1) / K.VIXY) - 1)).shift(-1).reindex(q.index).round(1); print(q.to_string())
a, _ = m.grezzi(); a = a[a.sim == "VIXY"].set_index("g"); print(a.loc[["2018-02-02", "2018-02-06", "2020-02-25", "2020-03-10", "2024-07-26", "2024-08-05"], ["ap", "ap_n", "ap_x"]].to_string()); print("borsa per anno", a.groupby([a.index.year, "ap_x"]).size().unstack().fillna(0).astype(int).to_dict("index"))
gi = [pd.Timestamp(x) for x in ("2018-02-05", "2018-02-06", "2020-03-09", "2020-03-16", "2024-08-05")]; prima = [g[g.searchsorted(x) - 1] for x in gi]
for f in sorted(ST.glob("*.csv")):
    p = pd.read_csv(f, parse_dates=["g"]).set_index("g").p.shift(1); print(f.stem, "VIXY tenuto la notte prima di", {str(x.date()): bool(p[q] < 0) for x, q in zip(gi, prima)})
oo = (A.VIXY.shift(-1) * K.VIXY.shift(-1) / A.VIXY - 1); u, v = oo[su].dropna(), oo[~su].dropna(); print("differenza VIXY al giorno p<0 meno p>=0:", round(1e4 * (u.mean() - v.mean()), 1), "pb, t", round((u.mean() - v.mean()) / (u.var() / len(u) + v.var() / len(v)) ** .5, 2))
d = pd.read_csv(m.R / "prova_235" / "serie_giornaliere.csv", parse_dates=["data"]).set_index("data"); big = d.SPY < -.02; s = d.premio_negativo_la_sera_prima.astype(bool); ieri = s.shift(1, fill_value=False); w = (d.V1 - d.SPY)[big]
for n, k in (("tenuto tutto il giorno", s & ieri), ("entrata", s & ~ieri), ("uscita all'apertura", ~s & ieri), ("senza VIXY", ~s & ~ieri)): print("SPY<-2%", n, (big & k).sum(), round(100 * w[k[big]].sum(), 1))
