"""Scarica pochi mesi di archivio tick in forex/ricerca/dati/revisione/ (mai nel repository). python3 -I forex/revisioni/repro/strumenti_scarica_tick.py EURUSD 2024 3 ..."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.ricerca import scarica as S
OUT = S.DATI / "revisione"; OUT.mkdir(exist_ok=True)
a = sys.argv[1:]
for c, y, m in zip(a[::3], a[1::3], a[2::3]):
    y, m = int(y), int(m); assert y <= 2024; f = OUT / f"tick_{c}_{y}{m:02d}.parquet"
    if f.exists(): continue
    b = S._prendi(f"{S.BASE}/tick-data-quotes/{c.lower()}/{y}/{m}", {"date": y, "datemonth": f"{y}{m:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": c})
    if b is None: print("manca", c, y, m, flush=True); continue
    d = S._csv(b, ["t", "bid", "ask", "v"], ",")
    grezza = pd.to_datetime(d["t"].str[:15], format="%Y%m%d %H%M%S") + pd.to_timedelta(d["t"].str[15:18].astype(int), unit="ms")
    o = pd.DataFrame({"grezza": grezza, "utc": S.ora_vera(grezza), "bid": d.bid.astype(float), "ask": d.ask.astype(float)}); o.to_parquet(f); print(c, y, m, len(o), flush=True)
