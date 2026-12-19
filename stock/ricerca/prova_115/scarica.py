"""Prova 115: scarica aste del Tesoro (fiscaldata), posizioni dei grandi operatori (New York Fed) e prezzi Yahoo di SHY, IEI, IEF, TLT, SPY.
Solo letture. Ogni file porta nel nome la data dello scarico; tutto tagliato con vault.taglia (niente dal 2 gennaio 2025).
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_115/scarica.py"""
import json, sys, time
from datetime import date
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca import vault

DATI = Path(__file__).resolve().parent / "dati"
OGGI = date.today().strftime("%Y%m%d")
FONDI = ["SHY", "IEI", "IEF", "TLT", "SPY"]
CHIAVI = ["PDPOSGSC-L2", "PDPOSGSC-G2L3", "PDPOSGSC-G3L6", "PDPOSGSC-G6L7", "PDPOSGSC-G7L11", "PDPOSGSC-G11L21", "PDPOSGSC-G21",
          "PDPOSGSC-G11"]  # G11 = la stessa fascia (oltre 11 anni) fino al 29 dicembre 2021, prima del cambio di serie del 2022
URL_ASTE = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"


def get(url, par=None):
    for t in range(8):
        r = requests.get(url, params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("troppi tentativi " + url)


def aste():
    f = DATI / f"aste_{OGGI}.csv"
    righe, pag = [], 1
    while True:
        j = get(URL_ASTE, {"filter": "auction_date:gte:2015-12-01,auction_date:lte:2024-12-31,security_type:in:(Note,Bond)",
                           "fields": "auction_date,announcemt_date,security_term,security_type,offering_amt,bid_to_cover_ratio,reopening,cusip,floating_rate,inflation_index_security,closing_time_comp",
                           "sort": "auction_date", "page[size]": 1000, "page[number]": pag})
        righe += j["data"]
        if pag >= int(j["meta"]["total-pages"]): break
        pag += 1
    d = pd.DataFrame(righe); d["auction_date"] = pd.to_datetime(d["auction_date"])
    d = vault.taglia(d.set_index("auction_date")).reset_index()
    d.to_csv(f, index=False); return len(d)


def posizioni():
    f = DATI / f"posizioni_ny_{OGGI}.csv"; righe = []
    for k in CHIAVI:
        j = get(f"https://markets.newyorkfed.org/api/pd/get/{k}.json")
        righe += [(x["asofdate"], x["keyid"], x["value"]) for x in j["pd"]["timeseries"]]
    d = pd.DataFrame(righe, columns=["asofdate", "keyid", "value"]); d["asofdate"] = pd.to_datetime(d["asofdate"])
    d = vault.taglia(d.set_index("asofdate")).reset_index(); d.to_csv(f, index=False); return len(d)


def prezzi():
    import yfinance as yf
    out = []
    for s in FONDI:
        for t in range(6):
            d = yf.download(s, start="2015-12-01", end="2025-01-01", auto_adjust=False, progress=False)
            if len(d): break
            time.sleep(10 * (t + 1))
        d.columns = [c[0] for c in d.columns]
        d = vault.taglia(d)[["Open", "Close", "Adj Close"]].copy(); d.insert(0, "simbolo", s); out.append(d)
    d = pd.concat(out); d.index.name = "data"; d.to_csv(DATI / f"prezzi_yahoo_{OGGI}.csv"); return len(d)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    print("aste", aste(), "posizioni", posizioni(), "prezzi", prezzi(), "data scarico", OGGI)
