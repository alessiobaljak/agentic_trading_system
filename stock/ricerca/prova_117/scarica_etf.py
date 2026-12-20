"""Scarica SMH e IGV giornalieri (aggiustati, 2016-2024) da Alpaca nella cartella dati/ di questa prova. Solo lettura di dati."""
import time
from pathlib import Path

import pandas as pd
import requests

QUI = Path(__file__).parent
DATI = QUI / "dati"; DATI.mkdir(exist_ok=True)


def scarica(simbolo):
    f = DATI / f"{simbolo}_1Day_2016-01-01_2024-12-31_all.csv"
    if f.exists():
        return f
    righe, pagina = [], None
    while True:
        par = {"symbols": simbolo, "timeframe": "1Day", "start": "2016-01-01", "end": "2025-01-01", "limit": 10000,
               "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3); continue
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(simbolo, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe).rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= pd.Timestamp("2024-12-31")]
    d.to_csv(f, index=False)
    return f


if __name__ == "__main__":
    for s in ("SMH", "IGV"):
        f = scarica(s); d = pd.read_csv(f, parse_dates=["ora"])
        print(s, len(d), d["ora"].min().date(), d["ora"].max().date())
