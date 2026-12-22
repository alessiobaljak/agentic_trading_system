"""Prova 148, passo 6: barre giornaliere Alpaca, grezze e rettificate, 2016-2024, per ogni (simbolo, data dell'evento: «asof»).
Le chiavi le aggiunge il proxy. Lancio: python3 -B -m stock.ricerca.prova_148.prezzi"""
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
OUT = QUI / "dati" / "prezzi"


def scarica(chiave) -> str:
    sim, asof, agg = chiave
    f = OUT / f"{sim}_{asof}_{agg}.csv"
    if f.exists():
        return ""
    righe, pagina = [], None
    while True:
        par = {"symbols": sim, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000,
               "adjustment": agg, "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3)
            continue
        if r.status_code != 200:
            return f"{sim} {r.status_code} {r.text[:80]}"
        j = r.json()
        righe += (j.get("bars") or {}).get(sim, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=["t", "o", "h", "l", "c", "v"])
    d.index = pd.to_datetime(d.pop("t").str[:10] if len(d) else d.pop("t"))
    d.index.name = "data"
    vault.taglia(d).to_csv(f) if len(d) else d.to_csv(f)
    return ""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(QUI / "eventi_legati.csv", keep_default_na=False)
    chiavi = [(r.simbolo, str(r.quando)[:10], a) for r in t[t.simbolo != ""].itertuples() for a in ("raw", "all")]
    with ThreadPoolExecutor(4) as pool:
        errori = [x for x in pool.map(scarica, sorted(set(chiavi))) if x]
    print("richieste", len(set(chiavi)), "errori", len(errori), errori[:5])


if __name__ == "__main__":
    main()
