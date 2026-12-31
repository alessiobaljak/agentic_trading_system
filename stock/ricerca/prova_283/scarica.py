"""Prova 283: scarica le posizioni allo scoperto della FINRA (sola lettura, una richiesta al secondo al massimo), solo date fino al 31/12/2024.
  python3 -m stock.ricerca.prova_283.scarica   ->  dati/p283/si/<data>.parquet (riprende da dove si era fermato)"""
import time
from pathlib import Path
import pandas as pd, requests

URL = "https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest"
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com", "Accept": "application/json", "Content-Type": "application/json"}
DIR = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p283/si")
CAMPI = ["settlementDate", "symbolCode", "issueName", "marketClassCode", "currentShortPositionQuantity", "previousShortPositionQuantity", "averageDailyVolumeQuantity",
         "stockSplitFlag", "revisionFlag"]
FINE = "2024-12-31"


def chiedi(corpo):
    for giro in range(4):
        time.sleep(1.05)
        r = requests.post(URL, json=corpo, headers=TESTA, timeout=90)
        if r.status_code == 200: return r
        if r.status_code == 204: return None
        print("risposta", r.status_code, flush=True); time.sleep(10)
    raise SystemExit("la FINRA non risponde: fermo")


def date_disponibili():
    r = chiedi({"limit": 5000, "fields": ["settlementDate"], "compareFilters": [{"fieldName": "symbolCode", "compareType": "EQUAL", "fieldValue": "AAPL"}]})
    return sorted({x["settlementDate"] for x in r.json() if x["settlementDate"] <= FINE})


def main():
    DIR.mkdir(parents=True, exist_ok=True)
    D = date_disponibili()
    print("date", len(D), D[0], D[-1], flush=True)
    for i, g in enumerate(D):
        f = DIR / f"{g}.parquet"
        if f.exists(): continue
        righe, salto = [], 0
        while True:
            r = chiedi({"limit": 5000, "offset": salto, "fields": CAMPI, "compareFilters": [{"fieldName": "settlementDate", "compareType": "EQUAL", "fieldValue": g}]})
            x = [] if r is None else r.json()
            righe += x; salto += len(x)
            if r is None or len(x) == 0 or salto >= int(r.headers.get("record-total", 0)): break
        d = pd.DataFrame(righe).reindex(columns=CAMPI)
        assert len(d) > 5000 and (d.settlementDate == g).all(), (g, len(d))
        d.drop(columns="settlementDate").to_parquet(f, index=False, compression="zstd")
        if i % 20 == 0: print(g, len(d), flush=True)
    print("fatto", len(list(DIR.glob("*.parquet"))), "date", round(sum(x.stat().st_size for x in DIR.glob("*.parquet")) / 1e6), "MB")


if __name__ == "__main__":
    main()
