"""Revisione 028/029: misure della checklist D. Clima = movimento del dollaro contro le nove valute nei 120 giorni di scambio prima dell'entrata (oltre +3% sale, sotto -3% scende, altrimenti fermo)."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import math, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio
from forex.revisioni.repro.p028_esami import cal
N = {n: pd.read_parquet(T / f"netti_{a}.parquet") for n, a in (("2000-2012", 2000), ("2013-2015", 2013), ("2016-2024", 2016))}
o = pd.concat([pd.read_parquet(T / "altri_giorni.parquet"), pd.read_parquet(T / "mie_operazioni.parquet")]); b = o.groupby("data").lordo.mean().sort_index(); dollaro = -b.rolling(120, min_periods=60).sum().shift(2)      # finisce due giorni prima: niente sovrapposizione
righe = []
for n, m in N.items():
    e = m.groupby("data").netto.sum() / 3; c = dollaro.reindex(e.index); q = pd.cut(c, [-9, -.03, .03, 9], labels=["dollaro in discesa", "fermo", "dollaro in salita"])
    k = e.groupby(q).agg(["size", "mean", "sum"]); print(n, {i: (int(r["size"]), f"{r['mean']*100:+.2f}% a evento", f"somma {r['sum']*100:+.1f}%") for i, r in k.iterrows()})
    a, z = e.index[0].year, e.index[-1].year; s = pd.Series(0.0, index=cal(a, z)); s[e.index] = e.to_numpy(); giu = math.sqrt((s.clip(upper=0) ** 2).mean()); cr = (1 + s).cumprod(); mx = cr.cummax(); sotto = (cr < mx * (1 - 1e-12)); dur = sotto.groupby((~sotto).cumsum()).sum().max()
    op = m.netto / 3; print(f"   Sharpe {s.mean()/s.std()*math.sqrt(260):.2f}, Sortino {s.mean()/giu*math.sqrt(260):.2f}; guadagni su perdite: operazioni {op[op>0].sum()/-op[op<0].sum():.2f}, eventi {e[e>0].sum()/-e[e<0].sum():.2f}; discesa più lunga {dur} giorni di scambio; investito {100*len(e)/len(s):.1f} giorni su 100; netto medio a operazione {m.netto.mean()*1e4:.1f} punti base, lordo {m.lordo.mean()*1e4:.1f}, costo {(m.lordo-m.netto).mean()*1e4:.1f}")
