"""Revisione 028/029: archivi degli scambi dei mesi con una riunione 2000-2012 (tutte le operazioni) e di otto riunioni a caso dopo; poi i calcoli delle due prove rifatti in dati/revisione_028. Uso: python3 -I p028_scarica_tick.py COPPIA ANNO MESE ..."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import pandas as pd
from forex.ricerca import scarica as S
OUT = S.DATI / "revisione_028/tick"; OUT.mkdir(exist_ok=True, parents=True)
a = sys.argv[1:]
for c, y, m in zip(a[::3], a[1::3], a[2::3]):
    y, m = int(y), int(m); assert y <= 2024; f = OUT / f"tick_{c}_{y}{m:02d}.parquet"
    if f.exists(): continue
    try: b = S._prendi(f"{S.BASE}/tick-data-quotes/{c.lower()}/{y}/{m}", {"date": y, "datemonth": f"{y}{m:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": c})
    except Exception as e: print("errore", c, y, m, repr(e)[:80], flush=True); continue
    if b is None: print("manca", c, y, m, flush=True); continue
    d = S._csv(b, ["t", "bid", "ask", "v"], ",")
    g = pd.to_datetime(d["t"].str[:15], format="%Y%m%d %H%M%S")
    o = pd.DataFrame({"utc": S.ora_vera(g), "bid": d.bid.astype(float), "ask": d.ask.astype(float)}); o.to_parquet(f); print(c, y, m, len(o), len(b), flush=True)
