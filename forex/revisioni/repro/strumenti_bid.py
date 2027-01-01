"""Punto 2: le candele a un minuto sono il prezzo di vendita? etichetta = inizio del minuto? tabella delle differenze fuori dai mesi a campione. python3 -m forex.revisioni.repro.strumenti_bid"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese
T = Path("forex/ricerca/dati/revisione"); D = Path("forex/ricerca/dati/minuti"); pd.set_option("display.width", 220)
righe, tab = [], []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_"); t = pd.read_parquet(f); t = t[t.utc.notna()]; m = pd.read_parquet(D / f"{c}_{am[:4]}.parquet").astype(float)
    k = t.utc.dt.floor("min")
    for nome, v in (("vendita", t.bid), ("medio", (t.bid + t.ask) / 2), ("acquisto", t.ask)):
        g = v.groupby(k.to_numpy()).agg(["first", "max", "min", "last"]); g.columns = list("ohlc")
        for sp in ((0, 1, -1) if nome == "vendita" else (0,)):
            j = m.join(g.set_axis(g.index + pd.Timedelta(minutes=sp)), rsuffix="t", how="inner")
            righe.append(dict(coppia=c, mese=am, prezzo=nome, spost=sp, n=len(j), minuti_m1=int((m.index.strftime("%Y%m") == am).sum()), minuti_tick=len(g), **{x: f"{((j[x + 't'] / j[x] - 1).abs() < 3e-6).mean():.3f}" for x in "ohlc"}, scarto_medio_pb=round(float((j.ct / j.c - 1).mean() * 1e4), 3)))
    s = (t.ask - t.bid) / (t.ask + t.bid) * 2; ny = k.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    mm = s.groupby(k.to_numpy()).agg(["median", "last", "first", "max"]); i = pd.DatetimeIndex(mm.index); q = spese.differenza(c, i) - spese.RICARICO; h = i.tz_localize("UTC").tz_convert("America/New_York").hour
    fasce = pd.cut(h, [-1, 2, 7, 11, 15, 16, 17, 19, 23], labels=["0-2", "3-7", "8-11", "12-15", "16", "17", "18-19", "20-23"])
    u = pd.DataFrame({"vera": mm["median"].to_numpy(), "tab": q, "f": fasce}).groupby("f", observed=True).mean() * 1e4
    tab.append(pd.concat({f"{c} {am}": u.T.round(2)})); print(c, am, "prezzi rovesciati", f"{(t.ask < t.bid).mean():.2e}", "differenza zero", f"{(t.ask == t.bid).mean():.3f}", "media vera / tabella (pb)", round(mm["median"].mean() * 1e4, 2), round(q.mean() * 1e4, 2))
print(pd.DataFrame(righe).to_string(index=False)); print(pd.concat(tab).to_string())
