"""Prova 114: scarica le azioni societarie (cambi di nome, scorpori, fusioni) 2016-2024 da data.alpaca.markets (solo lettura).
Lancio: python3 -I stock/ricerca/prova_114/scarica.py"""
import json, sys, time
from pathlib import Path
import requests
DATI = Path(__file__).resolve().parent / "dati"
BASE = "https://data.alpaca.markets/v1/corporate-actions"

def get(par):
    for t in range(8):
        r = requests.get(BASE, params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("troppi tentativi")

out = {}
for tipo in ("name_change", "spin_off", "cash_merger", "stock_merger", "stock_and_cash_merger"):
    righe = []
    for anno in range(2016, 2025):          # niente dal 2025
        pagina = None
        while True:
            par = {"types": tipo, "start": f"{anno}-01-01", "end": f"{anno}-12-31", "limit": 1000}
            if pagina: par["page_token"] = pagina
            j = get(par)
            for k, v in j["corporate_actions"].items(): righe += v
            pagina = j.get("next_page_token")
            if not pagina: break
    out[tipo] = righe
    print(tipo, len(righe), json.dumps(righe[0]) if righe else "")
(DATI / "azioni_societarie.json").write_text(json.dumps(out))
