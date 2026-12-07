"""Le aste del Tesoro americano (scheda I48 del banco di prova), dalla banca dati Fiscal Data del Tesoro: gratuita, senza chiave.

    https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query

Si chiedono solo le aste del tipo e della durata voluti (per la I48: «Note» a «2-Year») **dal 1° gennaio 2015 al 31 dicembre 2024**: il
filtro sulla data è nella domanda, quindi niente del periodo chiuso arriva (e un controllo lo verifica). Controllato il 7 dicembre 2026
sulle aste del 2015-2024: 160 righe, di cui 40 a tasso variabile (che nella banca dati hanno anch'esse «security_type» «Note» e
«security_term» «2-Year», ma «floating_rate» «Yes») e 9 riaperture; la scelta fra queste la fa chi usa i dati (la scheda). La cache sta
fuori dal repository (`archivio.cartella_dati`).
"""
from __future__ import annotations

import time
from datetime import date

import pandas as pd
import requests

from stock.dati import archivio

URL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
FINO = date(2024, 12, 31)
CAMPI = ("auction_date", "announcemt_date", "issue_date", "security_type", "security_term", "floating_rate", "inflation_index_security",
         "reopening", "cusip")


def _pagina(parametri: dict, tentativi: int = 4) -> dict:
    for n in range(tentativi):
        r = requests.get(URL, params=parametri, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(2 ** (n + 1))
    r.raise_for_status()
    raise RuntimeError(f"Fiscal Data: risposta {r.status_code}")


def scarica(tipo: str, durata: str, dal: date, al: date) -> pd.DataFrame:
    """Le aste di `tipo` e `durata` con la data dell'asta da `dal` ad `al` (al massimo il 31 dicembre 2024), tutte le pagine."""
    if al > FINO:
        raise ValueError(f"le aste si chiedono solo fino al {FINO}: niente del periodo chiuso")
    righe, numero = [], 1
    while True:
        js = _pagina({"filter": f"security_type:eq:{tipo},security_term:eq:{durata},auction_date:gte:{dal.isoformat()},"
                                f"auction_date:lte:{al.isoformat()}",
                      "fields": ",".join(CAMPI), "sort": "auction_date", "page[size]": 1000, "page[number]": numero})
        righe += js.get("data") or []
        pagine = int((js.get("meta") or {}).get("total-pages") or 1)
        if numero >= pagine:
            break
        numero += 1
    return tabella(righe)


def tabella(righe: list[dict]) -> pd.DataFrame:
    """Le righe della banca dati in una tabella, con le date come date; senza niente dopo il 31 dicembre 2024 (controllato)."""
    d = pd.DataFrame(righe, columns=list(CAMPI))
    for c in ("auction_date", "announcemt_date", "issue_date"):
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce").dt.date
    if d["auction_date"].isna().any():
        raise ValueError("Fiscal Data: aste senza la data dell'asta")
    d = d[[g <= FINO for g in d["auction_date"]]].sort_values(["auction_date", "cusip"]).reset_index(drop=True)
    return d


def aste(tipo: str = "Note", durata: str = "2-Year", dal: date = date(2015, 1, 1), al: date = FINO, cartella=None) -> pd.DataFrame:
    """Le aste dalla cache fuori dal repository, o dalla banca dati del Tesoro (poi tenute nella cache)."""
    f = archivio.cartella_dati(cartella) / "tesoro" / f"aste_{tipo}_{durata}_{dal.isoformat()}_{al.isoformat()}.csv"
    if f.exists():
        return tabella(pd.read_csv(f, dtype=str).where(lambda x: x.notna(), None).to_dict("records"))
    d = scarica(tipo, durata, dal, al)
    f.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(f, index=False)
    return d
