"""Le quote in circolazione dei fondi di ProShares (scheda I105 del banco di prova): i file storici del valore netto, gratuiti e senza
chiave, uno per fondo.

    https://accounts.profunds.com/etfdata/ByFund/SSO-historical_nav.csv

Colonne (controllate il 7 dicembre 2026 sul file di SSO, solo l'intestazione e il formato, con le righe dal 2025 tolte appena lette):
Date (mese/giorno/anno, le righe dalla più recente), ProShares Name, Ticker, NAV, Prior NAV, NAV Change (%), NAV Change ($), Shares
Outstanding (000), Assets Under Management. **Le righe dal 1° gennaio 2025 si tolgono appena lette**, prima della cache; la cache sta
fuori dal repository (`archivio.cartella_dati`, come i prezzi). Il programma non chiede mai le date dopo il 31 dicembre 2024: il file
le ha tutte, e si tagliano subito.
"""
from __future__ import annotations

import io
import time
from datetime import date

import pandas as pd
import requests

from stock.dati import archivio

URL = "https://accounts.profunds.com/etfdata/ByFund/{simbolo}-historical_nav.csv"
FINO = date(2024, 12, 31)
COLONNA = "Shares Outstanding (000)"


def leggi(testo: str, simbolo: str) -> pd.Series:
    """Le quote in circolazione (in migliaia) per giorno, dal testo del file di ProShares, **solo fino al 31 dicembre 2024**: le righe
    dopo si tolgono appena lette. Una data illeggibile, una data doppia o l'intestazione diversa fermano la lettura."""
    d = pd.read_csv(io.StringIO(testo))
    d.columns = [str(c).strip() for c in d.columns]
    if "Date" not in d.columns or COLONNA not in d.columns:
        raise ValueError(f"ProShares {simbolo}: intestazione inattesa {list(d.columns)}")
    giorni = pd.to_datetime(d["Date"].astype(str).str.strip(), format="%m/%d/%Y", errors="coerce")
    if giorni.isna().any():
        raise ValueError(f"ProShares {simbolo}: {int(giorni.isna().sum())} date illeggibili (atteso mese/giorno/anno)")
    tieni = (giorni <= pd.Timestamp(FINO)).to_numpy()
    d, giorni = d[tieni], giorni[tieni]                     # il periodo chiuso si toglie appena letto
    quote = pd.to_numeric(d[COLONNA].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce").to_numpy(float)
    x = pd.Series(quote, index=pd.Index(giorni.dt.date, dtype=object), name=simbolo).dropna()
    if x.index.duplicated().any():
        raise ValueError(f"ProShares {simbolo}: date doppie nel file")
    x = x.sort_index()
    if len(x) and max(x.index) > FINO:
        raise SystemExit(f"ProShares {simbolo}: restano date del periodo chiuso")
    return x


def scarica(simbolo: str, tentativi: int = 4) -> str:
    for n in range(tentativi):
        r = requests.get(URL.format(simbolo=simbolo), timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code == 200:
            return r.text
        time.sleep(2 ** (n + 1))
    r.raise_for_status()
    raise RuntimeError(f"ProShares {simbolo}: risposta {r.status_code}")


def quote_in_circolazione(simbolo: str, cartella=None) -> pd.Series:
    """Le quote in circolazione (in migliaia) di un fondo per giorno, fino al 31 dicembre 2024, dalla cache fuori dal repository o da
    ProShares (poi tenute nella cache, già senza il periodo chiuso)."""
    f = archivio.cartella_dati(cartella) / "proshares" / f"{simbolo}.csv.gz"
    if f.exists():
        c = pd.read_csv(f, index_col=0)
        x = pd.Series(c.iloc[:, 0].to_numpy(float), index=pd.Index(pd.to_datetime(c.index).date, dtype=object), name=simbolo)
    else:
        x = leggi(scarica(simbolo), simbolo)
        f.parent.mkdir(parents=True, exist_ok=True)
        x.rename_axis("giorno").to_frame(COLONNA).to_csv(f)
    return x[[g <= FINO for g in x.index]]
