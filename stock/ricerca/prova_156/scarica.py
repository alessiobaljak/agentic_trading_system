"""Prova 156: scarico dei dati. Valore della quota e prezzi tagliati al 31 dicembre 2024 PRIMA di essere salvati.

    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_156.scarica
"""
from __future__ import annotations

import io
import json
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import dati_comuni, vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
COPPIE = {"JNK": "HYG", "SJNK": "SHYG", "SPIB": "VCIT", "SPSB": "VCSH", "SPLB": "VCLT", "SPAB": "AGG", "SPTL": "TLT",
          "SPTI": "IEF", "TIPX": "TIP", "SPIP": "TIP", "WIP": "TIP", "BWX": "IGOV", "BWZ": "IGOV", "IBND": "IGOV",
          "EBND": "EMLC", "TFI": "MUB", "SHM": "SUB", "HYMB": "MUB", "CWB": "ICVT", "PSK": "PFF", "SRLN": "BKLN",
          "FLRN": "FLOT", "SPMB": "MBB"}
FONDI = list(COPPIE)
ALTRI = sorted(set(COPPIE.values()))
TUTTI = FONDI + ALTRI + ["SPY"]
INIZIO = "2006-01-01"
URL = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{}.xlsx"
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def valore(simbolo: str) -> dict:
    r = requests.get(URL.format(simbolo.lower()), headers=TESTA, timeout=50)
    r.raise_for_status()
    g = pd.read_excel(io.BytesIO(r.content), header=None)
    intestazione = [str(x).strip() for x in g.iloc[3, :4]]
    if intestazione != ["Date", "NAV", "Shares Outstanding", "Total Net Assets"]:
        raise ValueError(f"intestazione inattesa {intestazione}")
    d = g.iloc[4:, :2].copy()
    d.columns = ["data", "nav"]
    d["data"] = pd.to_datetime(d["data"], format="%d-%b-%Y", errors="coerce")
    d = d.dropna(subset=["data"])
    d["nav"] = pd.to_numeric(d["nav"], errors="coerce")
    d = vault.taglia(d.set_index("data").sort_index())
    vault.controlla_serie(d)
    d.to_csv(DATI / f"nav_{simbolo}.csv")
    return {"righe": len(d), "prima": str(d.index.min().date()), "ultima": str(d.index.max().date())}


def main() -> None:
    DATI.mkdir(exist_ok=True)
    inizio = time.time()
    fr = DATI / "scarico_nav.json"
    reg = json.loads(fr.read_text()) if fr.exists() else {"fondi": {}, "errori": {}}
    for s in FONDI:
        if (DATI / f"nav_{s}.csv").exists():
            continue
        if time.time() - inizio > 40:
            fr.write_text(json.dumps(reg, indent=1))
            print("da rilanciare")
            return
        try:
            reg["fondi"][s] = valore(s)
            reg["errori"].pop(s, None)
        except Exception as e:
            reg["errori"][s] = f"{type(e).__name__}: {e}"[:200]
    reg.setdefault("scaricato_utc", pd.Timestamp.now(tz="UTC").isoformat())
    fr.write_text(json.dumps(reg, indent=1))

    import yfinance as yf

    fsp = DATI / "splits.json"
    if not fsp.exists():
        sp = {}
        for s in TUTTI:
            x = yf.Ticker(s).splits
            if len(x):
                x.index = x.index.tz_localize(None).normalize()
            sp[s] = {str(k.date()): float(v) for k, v in x.items()}
        fsp.write_text(json.dumps(sp, indent=1))

    dati_comuni.DATI = DATI
    dati_comuni.giornalieri_yahoo(TUTTI, inizio=INIZIO)
    if time.time() - inizio > 40:
        print("da rilanciare")
        return
    for s in TUTTI:
        dati_comuni.barre_alpaca(s, "1Day", "2016-01-01", "2025-01-01", "split")
        if time.time() - inizio > 45:
            print("da rilanciare")
            return

    f = DATI / "prestabili.csv"
    if not f.exists():
        righe = []
        for s in TUTTI:
            r = requests.get(f"https://paper-api.alpaca.markets/v2/assets/{s}", timeout=30)
            if r.status_code == 404:
                righe.append({"simbolo": s, "easy_to_borrow": False, "shortable": False, "stato": "assente"})
                continue
            r.raise_for_status()
            a = r.json()
            righe.append({"simbolo": s, "easy_to_borrow": a.get("easy_to_borrow"), "shortable": a.get("shortable"),
                          "stato": a.get("status")})
        d = pd.DataFrame(righe)
        d["letto_utc"] = pd.Timestamp.now(tz="UTC").isoformat()
        d.to_csv(f, index=False)
    print("fatto; errori valore:", reg["errori"])


if __name__ == "__main__":
    main()
