"""Prova 365: quali serie giornaliere Yahoo sono in casa e da quando (solo righe e date, filtrate al 31/12/2024). Legge copie di prezzi, nessun rendimento."""
import re
from pathlib import Path
import pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
FINE = "2024-12-31"
meglio = {}
for f in sorted(D.rglob("*.csv")):
    n = f.name
    rel = str(f.relative_to(D))
    if rel.startswith("chiuso") or "specchio" in rel or "alias" in rel or n.startswith("alpaca"):
        continue
    m = re.fullmatch(r"(?:p\w+?_)?(?:yahoo_)?(\^?[A-Z0-9]{2,6}|SPY|QQQ)(?:_yahoo)?\.csv", n)
    if not m:
        continue
    try:
        d = pd.read_csv(f)
    except Exception:
        continue
    col = {c.lower().replace(" ", "").replace("_", ""): c for c in d.columns}
    data = col.get("date") or col.get("data")
    if data is None or "close" not in col:
        continue
    g = d[data].astype(str).str[:10]
    g = g[(g >= "1990-01-01") & (g <= FINE)]
    if len(g) < 500:
        continue
    piena = all(k in col for k in ("open", "high", "low", "adjclose", "volume"))
    s = m.group(1)
    chiave = (not piena, g.min(), -len(g))
    if s not in meglio or chiave < meglio[s][0]:
        meglio[s] = (chiave, rel, g.min(), g.max(), len(g), piena)
for s, v in sorted(meglio.items(), key=lambda x: x[1][2]):
    print(s, v[2][:7], v[3][:7], "" if v[5] else "SOLO-CHIUSURA", v[1])
print("serie", len(meglio), "piene entro 2006:", sum(1 for v in meglio.values() if v[5] and v[2] < "2007"))
