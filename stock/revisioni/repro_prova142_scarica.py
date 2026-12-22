"""Revisione della prova 142 (22/12/2026): prezzo delle 15:45 dei sette fondi della base (SPY, TQQQ, SPXL, TECL, SQQQ, UVXY, TLT),
scaricato dal revisore in modo indipendente, per eseguire V1 e V3 alle 15:45 del giorno dopo (l'ora del demo, trappola 45) e per
ricontrollare `prova_142/dati/alpaca_1545.csv`. Solo giorni fino al 31/12/2024 (periodo chiuso intatto). Non scrive nella cartella della prova.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 /home/user/agentic_trading_system/stock/revisioni/repro_prova142_scarica.py"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
import requests

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import vault  # noqa: E402

FILE = RADICE / "stock" / "revisioni" / "repro_prova142_1545.csv"
FONDI = ["SPY", "TQQQ", "SPXL", "TECL", "SQQQ", "UVXY", "TLT"]


def get(url, par):
    for t in range(40):
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(3)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(3 + min(t, 10))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(url)


def principale():
    cal = get("https://paper-api.alpaca.markets/v2/calendar", {"start": "2016-01-01", "end": "2024-12-31"})
    chiude = {g["date"]: pd.Timestamp(f"{g['date']} {g['close']}", tz="America/New_York") for g in cal}
    righe = []
    for s in FONDI:
        pagina, ultime = None, {}
        while True:
            par = {"symbols": s, "timeframe": "15Min", "start": "2016-01-01T00:00:00-05:00", "end": "2024-12-31T17:00:00-05:00",
                   "limit": 10000, "adjustment": "split", "feed": "sip"}
            if pagina:
                par["page_token"] = pagina
            j = get("https://data.alpaca.markets/v2/stocks/bars", par)
            for b in (j.get("bars") or {}).get(s, []):
                t = pd.Timestamp(b["t"]).tz_convert("America/New_York")
                g = t.strftime("%Y-%m-%d")
                c = chiude.get(g)
                # barra che comincia 30 minuti prima della chiusura (15:30-15:45; 12:30-12:45 a metà orario): chiusura = ultimo scambio
                # prima delle 15:45. Se manca, nessun valore (il revisore non usa la barra prima, per contarle).
                if c is not None and t == c - pd.Timedelta(minutes=30):
                    ultime[g] = {"data": g, "simbolo": s, "ora_barra": t.isoformat(), "prezzo": float(b["c"]), "volume": int(b["v"])}
            pagina = j.get("next_page_token")
            if not pagina:
                break
        righe += list(ultime.values())
        print(s, "giorni con la barra delle 15:30", len(ultime), "su", len(chiude))
    d = pd.DataFrame(righe).sort_values(["data", "simbolo"])
    d.index = pd.to_datetime(d["data"])
    vault.controlla_serie(d)
    d.to_csv(FILE, index=False)


if __name__ == "__main__":
    principale()
