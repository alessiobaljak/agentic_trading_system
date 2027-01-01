"""Prova 347: codice SIC e tipo di depositi (N-CSR = fondo registrato) delle società con segnali, da data.sec.gov. Una richiesta ogni 2 secondi; riprende."""
import json, time
from pathlib import Path
import pandas as pd, requests

P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p347")
F = P / "societa.json"

o = pd.read_parquet(P / "giorni.parquet")
s = o[(o.z.abs() >= 2) & (o.e5.abs() >= 0.03)]
ciks = sorted(set(s.madre) | set(s.figlia))
fatte = json.loads(F.read_text()) if F.exists() else {}
for n, c in enumerate(ciks):
    if str(c) in fatte:
        continue
    time.sleep(2)
    r = requests.get(f"https://data.sec.gov/submissions/CIK{int(c):010d}.json", headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60)
    if r.status_code == 404:
        fatte[str(c)] = {"nome": "", "sic": "", "fondo": False, "manca": True}
    else:
        r.raise_for_status()
        j = r.json()
        fatte[str(c)] = {"nome": j["name"], "sic": j.get("sic", ""), "fondo": any(x.startswith("N-CSR") for x in j["filings"]["recent"]["form"])}
    F.write_text(json.dumps(fatte))
print("società", len(ciks), "finanziarie", sum(1 for c in ciks if str(fatte[str(c)]["sic"] or 0).isdigit() and 6000 <= int(fatte[str(c)]["sic"] or 0) <= 6299),
      "fondi", sum(fatte[str(c)]["fondo"] for c in ciks), "senza SIC", sum(not fatte[str(c)]["sic"] for c in ciks))
