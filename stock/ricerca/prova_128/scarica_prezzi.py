"""Prova 128: barre giornaliere Alpaca NON rettificate (prezzo e volumi veri, per il filtro dell'universo) dei titoli con un possibile
segnale, 2016-2024. Uscita: dati/barre_raw.csv.gz (simbolo, data, chiusura, volume, prezzo medio).
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.scarica_prezzi"""
from __future__ import annotations

import re
import time
from pathlib import Path

import pandas as pd
import requests

DATI = Path(__file__).parent / "dati"


def barre(simboli, aggiustamento="raw"):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(5)
            continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], aggiustamento) + barre(simboli[m:], aggiustamento)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"], b.get("vw")) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def acquisti_con_carica() -> pd.DataFrame:
    d = pd.read_csv(DATI / "openinsider_P_2015_2024.csv.gz", dtype=str, keep_default_na=False)
    d["fd"] = pd.to_datetime(d["Filing Date"])
    d["giorno"] = d["fd"].dt.normalize()
    d["valore"] = pd.to_numeric(d["Value"].str.replace(r"[\$,+]", "", regex=True), errors="coerce").fillna(0.0)
    d["simbolo"] = d["Ticker"].str.strip().str.upper()
    carica = d["Title"].str.strip().str.replace(r"\b10%|\bMember of a Group\b|[, ]", "", regex=True) != ""
    return d[carica & d["Trade Type"].str.startswith("P")]


def main():
    d = acquisti_con_carica()
    simboli = sorted(s for s in d["simbolo"].unique() if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s))
    righe = []
    for i in range(0, len(simboli), 100):
        righe += barre(simboli[i:i + 100])
    x = pd.DataFrame(righe, columns=["simbolo", "data", "chiusura", "volume", "medio"])
    assert x["data"].max() <= "2024-12-31"
    x.to_csv(DATI / "barre_raw.csv.gz", index=False)
    print("simboli chiesti", len(simboli), "con barre", x["simbolo"].nunique(), "righe", len(x))


if __name__ == "__main__":
    main()
