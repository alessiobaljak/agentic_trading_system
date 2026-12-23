"""Prova 154: scarico dei dati. Tutto è tagliato al 31 dicembre 2024 PRIMA di essere salvato.

    python3 -W ignore -m stock.ricerca.prova_154.scarica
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
FONDI = ("XLB XLE XLF XLI XLK XLP XLU XLV XLY XLRE XLC XAR XBI XES XHB XHE XHS XME XOP XPH XRT XSD XSW XTL XTN KBE KIE KRE "
         "XITK XNTK DIA MDY SPLG SPMD SPSM SPTM SPYG SPYV SPYD SDY MDYG MDYV SLYG SLYV SPDW SPEM GXC FEZ DWX WDIV GNR GII "
         "RWR RWX RWO CWI").split()
BASE = ["SPY", "SSO"]
YAHOO = {"SPLG": "SPYM"}  # stesso fondo, simbolo cambiato nel 2025 (AMBIGUITA.md, punto 1)
URL = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{}.xlsx"
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com"}
INIZIO_PREZZI = "2006-01-01"  # le regole dicono «dal 2014»; il 2006 serve solo alla misura accanto 2007-2015


def quote(simbolo: str) -> dict:
    r = requests.get(URL.format(simbolo.lower()), headers=TESTA, timeout=90)
    r.raise_for_status()
    g = pd.read_excel(io.BytesIO(r.content), header=None)
    intestazione = [str(x).strip() for x in g.iloc[3, :4]]
    if intestazione != ["Date", "NAV", "Shares Outstanding", "Total Net Assets"]:
        raise ValueError(f"intestazione inattesa {intestazione}")
    d = g.iloc[4:, :4].copy()
    d.columns = ["data", "nav", "quote", "patrimonio"]
    d["data"] = pd.to_datetime(d["data"], format="%d-%b-%Y", errors="coerce")
    d = d.dropna(subset=["data"])
    for c in ("nav", "quote", "patrimonio"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.set_index("data").sort_index()
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(DATI / f"quote_{simbolo}.csv")
    return {"righe": len(d), "prima": str(d.index.min().date()) if len(d) else "", "ultima": str(d.index.max().date()) if len(d) else "",
            "vuoti_quote": int(d["quote"].isna().sum()), "doppie": int(d.index.duplicated().sum())}


def main() -> None:
    DATI.mkdir(exist_ok=True)
    reg = {"scaricato_utc": pd.Timestamp.now(tz="UTC").isoformat(), "fondi": {}, "errori": {}}
    for s in FONDI:
        if (DATI / f"quote_{s}.csv").exists():
            continue
        for tentativo in range(3):
            try:
                reg["fondi"][s] = quote(s)
                reg["errori"].pop(s, None)
                break
            except Exception as e:  # il fondo che non si scarica si esclude e si scrive
                reg["errori"][s] = f"{type(e).__name__}: {e}"[:200]
                time.sleep(3)
    if reg["fondi"] or reg["errori"]:
        (DATI / "scarico_quote.json").write_text(json.dumps(reg, indent=1), encoding="utf-8")

    import yfinance as yf

    fsp = DATI / "splits.json"
    if not fsp.exists():
        sp = {}
        for s in FONDI:
            x = yf.Ticker(YAHOO.get(s, s)).splits
            if len(x):
                x.index = x.index.tz_localize(None).normalize()
                x = x[x.index <= vault.FINE_SVILUPPO]
            sp[s] = {str(k.date()): float(v) for k, v in x.items()}
        fsp.write_text(json.dumps(sp, indent=1), encoding="utf-8")

    dati_comuni.DATI = DATI  # i prezzi restano nella cartella della prova
    dati_comuni.giornalieri_yahoo([YAHOO.get(s, s) for s in FONDI] + BASE, inizio=INIZIO_PREZZI)

    f = DATI / "prestabili.csv"
    if not f.exists():
        righe = []
        for s in FONDI:
            r = requests.get(f"https://paper-api.alpaca.markets/v2/assets/{YAHOO.get(s, s)}", timeout=60)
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
    print("fatto; errori quote:", reg["errori"])


if __name__ == "__main__":
    main()
