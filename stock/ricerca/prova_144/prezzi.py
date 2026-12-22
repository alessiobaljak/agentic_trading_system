"""Prova 144, passo 3: barre giornaliere Alpaca grezze («raw») e rettificate («all») di ogni simbolo coperto. Usa il file già in
stock/ricerca/dati/ (quello della 70) se c'è; il resto si salva in prova_144/dati/barre/ (ignorato da git). Fino al 31/12/2024.
Lancio: python3 -B -W ignore -m stock.ricerca.prova_144.prezzi"""
from __future__ import annotations
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
COMUNE = QUI.parent / "dati"
BARRE = QUI / "dati" / "barre"


def percorso(s: str, tipo: str) -> Path:
    n = f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"
    return COMUNE / n if (COMUNE / n).exists() else BARRE / n


def scarica(s: str, tipo: str) -> str:
    f = percorso(s, tipo)
    if f.exists():
        return ""
    righe, pagina = [], None
    while True:
        par = {"symbols": s, "timeframe": "1Day", "start": "2015-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": tipo, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        for _ in range(40):
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
            except requests.RequestException:
                time.sleep(5)
                continue
            if r.status_code != 429:
                break
            time.sleep(5)
        if r.status_code != 200:
            return f"{s} {tipo} {r.status_code}"
        j = r.json()
        righe += (j.get("bars") or {}).get(s, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=None if righe else ["t", "o", "h", "l", "c", "v", "n", "vw"])
    d = d.rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume", "n": "Scambi", "vw": "PrezzoMedio"})
    d["ora"] = d["ora"].astype(str).str[:10]
    d = d[d["ora"] <= "2024-12-31"]
    d.to_csv(f, index=False)
    return ""


def main() -> None:
    BARRE.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(QUI / "copertura_eventi.csv", keep_default_na=False)
    simboli = sorted(set(t["unito"]) - {""})
    lavori = [(s, k) for s in simboli for k in ("raw", "all") if not percorso(s, k).exists()]
    print("simboli", len(simboli), "da scaricare", len(lavori), flush=True)
    with ThreadPoolExecutor(3) as p:
        errori = [e for e in p.map(lambda a: scarica(*a), lavori) if e]
    print("errori", len(errori), errori[:10])


if __name__ == "__main__":
    main()
