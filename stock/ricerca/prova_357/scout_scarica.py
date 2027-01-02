"""Prova 357: scarica gli indici trimestrali della SEC (2014-2024) e i dati dei moduli 3/4/5 (2015-2024, per il simbolo di borsa)."""
import time
from pathlib import Path
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}

lavori = []
for anno in range(2014, 2025):
    for q in range(1, 5):
        lavori.append((f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/master.gz", f"master_{anno}q{q}.gz"))
for anno in range(2015, 2025):
    for q in range(1, 5):
        lavori.append((f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{anno}q{q}_form345.zip", f"f345_{anno}q{q}.zip"))

male = []
for url, nome in lavori:
    f = QUI / nome
    if f.exists():
        continue
    r = requests.get(url, headers=UA, timeout=180)
    if r.status_code == 200:
        f.write_bytes(r.content)
    else:
        male.append((nome, r.status_code))
        if r.status_code in (403, 429):
            break
    time.sleep(2.0)
print("scaricati", len(list(QUI.glob("*.gz"))), len(list(QUI.glob("*.zip"))), "errori", male[:5])
