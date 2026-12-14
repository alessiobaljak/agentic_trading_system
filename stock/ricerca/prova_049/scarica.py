"""Prova 49: scarico dei rapporti CFTC (Traders in Financial Futures, solo futures) dall'API aperta, senza chiave.
Solo righe fino al 31 dicembre 2024 (periodo chiuso: niente dal 2025). Salva in stock/ricerca/dati/p49_cftc_<nome>.csv.

    python3 -m stock.ricerca.prova_049.scarica
"""
from __future__ import annotations

import requests
import pandas as pd

from stock.ricerca.dati_comuni import DATI
from stock.ricerca import vault

URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CODICI = {"13874+": "SP500", "042601": "UST2Y", "044601": "UST5Y", "043602": "UST10Y", "020601": "USTBOND", "020604": "ULTRABOND"}
NUMERICI = ["open_interest_all", "lev_money_positions_long", "lev_money_positions_short", "asset_mgr_positions_long",
            "asset_mgr_positions_short", "dealer_positions_long_all", "dealer_positions_short_all"]


def file_di(codice: str):
    return DATI / f"p49_cftc_{CODICI[codice]}.csv"


def scarica(codice: str) -> pd.DataFrame:
    f = file_di(codice)
    if not f.exists():
        DATI.mkdir(exist_ok=True)
        fine = vault.FINE_SVILUPPO.strftime("%Y-%m-%dT23:59:59")
        par = {"$where": f"cftc_contract_market_code='{codice}' AND report_date_as_yyyy_mm_dd<='{fine}'",
               "$limit": 50000, "$order": "report_date_as_yyyy_mm_dd"}
        r = requests.get(URL, params=par, timeout=120)
        r.raise_for_status()
        d = pd.DataFrame(r.json())
        d = d.rename(columns={"report_date_as_yyyy_mm_dd": "data", "cftc_contract_market_code": "codice"})
        for c in NUMERICI:
            d[c] = pd.to_numeric(d[c])
        d["data"] = pd.to_datetime(d["data"]).dt.normalize()
        d = vault.taglia(d.set_index("data")).reset_index()
        d[["data", "codice", "contract_market_name"] + NUMERICI].to_csv(f, index=False)
    return pd.read_csv(f, dtype={"codice": str}, parse_dates=["data"])


if __name__ == "__main__":
    for c in CODICI:
        d = scarica(c)
        print(c, CODICI[c], len(d), d["data"].min().date(), d["data"].max().date(), "duplicati", int(d["data"].duplicated().sum()),
              "giorni_sett", d["data"].dt.dayofweek.value_counts().to_dict(), d["contract_market_name"].unique().tolist())
