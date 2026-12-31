"""Prova 283: sonda dell'interrogazione FINRA (sola lettura). Non calcola rendimenti."""
import time, requests

URL = "https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest"
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com", "Accept": "application/json", "Content-Type": "application/json"}

for giorno in ("2017-12-29", "2018-06-29", "2021-05-28", "2021-06-15", "2024-12-31"):
    corpo = {"limit": 3, "compareFilters": [{"fieldName": "settlementDate", "compareType": "EQUAL", "fieldValue": giorno},
                                            {"fieldName": "symbolCode", "compareType": "EQUAL", "fieldValue": "AAPL"}]}
    r = requests.post(URL, json=corpo, headers=TESTA, timeout=60)
    print(giorno, r.status_code, r.headers.get("record-total"), r.text[:600] if giorno == "2024-12-31" else len(r.text), flush=True)
    time.sleep(1.1)
    r = requests.post(URL, json={"limit": 1, "compareFilters": corpo["compareFilters"][:1]}, headers=TESTA, timeout=60)
    print("  righe della data:", r.headers.get("record-total"))
    time.sleep(1.1)
