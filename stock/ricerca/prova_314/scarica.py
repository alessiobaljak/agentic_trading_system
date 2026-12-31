"""Prova 314: barre al minuto di VIXY (grezze e rettificate) 2016-2024, sola seduta normale, e calendario di borsa. Solo letture, al massimo 37 richieste al minuto.
    python3 -m stock.ricerca.prova_314.scarica
Nessun rendimento calcolato qui."""
from __future__ import annotations

import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

QUI = DATI / "p314"
PAUSA = 1.65


def chiedi(url, par):
    while True:
        time.sleep(PAUSA)
        r = requests.get(url, params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(10)
            continue
        r.raise_for_status()
        return r.json()


def calendario() -> None:
    f = QUI / "calendario.csv"
    if f.exists():
        return
    j = chiedi("https://paper-api.alpaca.markets/v2/calendar", {"start": "2015-12-01", "end": "2024-12-31"})
    d = pd.DataFrame(j)[["date", "open", "close"]]
    d = d[d["date"] <= "2024-12-31"]
    d.to_csv(f, index=False)


def minuti(aggiustamento: str) -> None:
    f = QUI / f"VIXY_1min_{aggiustamento}.parquet"
    if f.exists():
        return
    pezzi = []
    for anno in range(2016, 2025):
        righe, pagina = [], None
        while True:
            par = {"symbols": "VIXY", "timeframe": "1Min", "start": f"{anno}-01-01", "end": f"{anno}-12-31T23:59:00-05:00", "limit": 10000,
                   "adjustment": aggiustamento, "feed": "sip"}
            if pagina:
                par["page_token"] = pagina
            j = chiedi("https://data.alpaca.markets/v2/stocks/bars", par)
            righe += (j.get("bars") or {}).get("VIXY", [])
            pagina = j.get("next_page_token")
            if not pagina:
                break
        d = pd.DataFrame(righe).rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})
        d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York")
        d = d.set_index("ora").sort_index()[["Open", "High", "Low", "Close", "Volume"]]
        mi = d.index.hour * 60 + d.index.minute
        pezzi.append(d[(mi >= 570) & (mi < 960)])
        print(aggiustamento, anno, len(pezzi[-1]), flush=True)
    d = pd.concat(pezzi)
    d = d[~d.index.duplicated()]
    vault.controlla_serie(d)
    d.to_parquet(f)


if __name__ == "__main__":
    QUI.mkdir(parents=True, exist_ok=True)
    calendario()
    for a in ("raw", "all"):
        minuti(a)
    print("fatto")
