"""Prova 80: scarico dei rapporti CFTC («disaggregated futures only», 72hh-3qpy) per 6 mercati, dei 6 fondi quotati (Yahoo, «Mozilla/5.0») e di DTB3.
Solo righe fino al 31/12/2024 (stock/VAULT.md). Una richiesta per mercato e per fondo; se il file esiste non si riscarica.

    python3 -m stock.ricerca.prova_080.scarica
Controllo dei nomi: il nome del mercato nello scarico deve contenere la parola attesa (MERCATI[...]["parola"]); un nome che non torna ferma la prova.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.contanti import _leggi as _dtb3_comune

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
URL_CFTC = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
AGENTE = {"User-Agent": "Mozilla/5.0"}
PERIOD1, PERIOD2 = 1104537600, 1735603200      # 1/1/2005 e 31/12/2024 00:00 UTC (Yahoo non da' il 31/12/2024: ultimo giorno 30/12/2024)
MERCATI = {  # nome breve: codice CFTC, fondo, parola attesa nel nome del mercato
    "oro": {"codice": "088691", "fondo": "GLD", "parola": ("GOLD",)},
    "argento": {"codice": "084691", "fondo": "SLV", "parola": ("SILVER",)},
    "petrolio": {"codice": "067651", "fondo": "USO", "parola": ("WTI", "CRUDE OIL, LIGHT SWEET")},
    "rame": {"codice": "085692", "fondo": "CPER", "parola": ("COPPER",)},
    "euro": {"codice": "099741", "fondo": "FXE", "parola": ("EURO FX",)},
    "yen": {"codice": "097741", "fondo": "FXY", "parola": ("JAPANESE YEN",)},
}
NUM = ["prod_merc_positions_long", "prod_merc_positions_short", "m_money_positions_long_all", "m_money_positions_short_all", "open_interest_all"]


def cftc(nome: str) -> pd.DataFrame:
    f = DATI / f"cftc_{nome}.csv"
    if not f.exists():
        DATI.mkdir(exist_ok=True)
        cod = MERCATI[nome]["codice"]
        fine = vault.FINE_SVILUPPO.strftime("%Y-%m-%dT23:59:59")
        par = {"$where": f"cftc_contract_market_code='{cod}' AND report_date_as_yyyy_mm_dd<='{fine}'", "$limit": 50000, "$order": "report_date_as_yyyy_mm_dd"}
        r = requests.get(URL_CFTC, params=par, timeout=120); r.raise_for_status()
        d = pd.DataFrame(r.json())
        d["data"] = pd.to_datetime(d["report_date_as_yyyy_mm_dd"]).dt.normalize()
        for c in NUM:
            d[c] = pd.to_numeric(d[c])
        d = vault.taglia(d.set_index("data")).reset_index()
        vault.controlla_serie(d.set_index("data"), prova=80)
        d[["data", "cftc_contract_market_code", "market_and_exchange_names"] + NUM].to_csv(f, index=False)
        time.sleep(1.0)
    return pd.read_csv(f, dtype={"cftc_contract_market_code": str}, parse_dates=["data"])


def controlla_nomi() -> dict:
    """Per ogni mercato i nomi distinti e se contengono la parola attesa: un nome che non torna ferma la prova."""
    out = {}
    for n, m in MERCATI.items():
        d = cftc(n)
        nomi = sorted(d["market_and_exchange_names"].unique().tolist())
        ok = all(any(w in x.upper() for w in m["parola"]) for x in nomi) and (d["cftc_contract_market_code"] == m["codice"]).all()
        out[n] = {"nomi": nomi, "ok": bool(ok)}
        if not ok:
            raise SystemExit(f"FERMA: il nome del mercato {n} ({m['codice']}) non torna: {nomi}")
    return out


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"yahoo_{s}.csv"
    if not f.exists():
        DATI.mkdir(exist_ok=True)
        r = requests.get(URL_YAHOO.format(s=s), params={"period1": PERIOD1, "period2": PERIOD2, "interval": "1d", "events": "div,splits"}, headers=AGENTE, timeout=60)
        r.raise_for_status()
        res = r.json()["chart"]["result"][0]
        q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
        ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
        d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
        d.index.name = "Date"
        d = vault.taglia(d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index())
        vault.controlla_serie(d, prova=80)
        d.to_csv(f)
        time.sleep(1.0)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True)).sort_index()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def dtb3() -> pd.Series:
    """DTB3 del file comune (stesso di contanti.py), fino al 31/12/2024."""
    return _dtb3_comune()


if __name__ == "__main__":
    nomi = controlla_nomi()
    for n, v in nomi.items():
        d = cftc(n)
        print(n, MERCATI[n]["codice"], len(d), d["data"].min().date(), d["data"].max().date(), v["nomi"])
    for m in MERCATI.values():
        d = fondo(m["fondo"])
        print(m["fondo"], len(d), d.index[0].date(), d.index[-1].date())
