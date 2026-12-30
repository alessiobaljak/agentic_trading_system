"""Revisione prova 235, passo 2: seconda fonte dei prezzi (Yahoo, solo fino al 31/12/2024). Uso: python3 02_yahoo.py <cartella di appoggio>"""
import sys
from pathlib import Path
import pandas as pd
import requests
UA = {"User-Agent": "Mozilla/5.0"}
FUORI = Path(sys.argv[1]); FUORI.mkdir(parents=True, exist_ok=True)


def yh(s, a="1990-01-01"):
    p1 = int(pd.Timestamp(a, tz="UTC").timestamp()); p2 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp())
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params=dict(period1=p1, period2=p2, interval="1d", events="div,split"), headers=UA, timeout=60)
    r.raise_for_status(); j = r.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]
    d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")})
    d["adj"] = j["indicators"]["adjclose"][0]["adjclose"] if "adjclose" in j["indicators"] else d.close
    d.index = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None); d.index.name = "g"
    d = d[d.index <= "2024-12-31"]
    print(s, d.index[0].date(), d.index[-1].date(), len(d), "frazionamenti", [(str(pd.Timestamp(x["date"], unit="s").date()), x["splitRatio"]) for x in j.get("events", {}).get("splits", {}).values() if pd.Timestamp(x["date"], unit="s") <= pd.Timestamp("2024-12-31")])
    return d


for s in ("VIXY", "SVXY", "SPY", "^VIX"):
    yh(s).to_csv(FUORI / f"y_{s.strip('^')}.csv")
