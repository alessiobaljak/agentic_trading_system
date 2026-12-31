"""Conta quante societa' hanno le voci dei bilanci che servono (SEC, XBRL frames). Solo conteggi, nessun prezzo.
Ricavi incassati e non ancora contati (anticipi dei clienti) per la prova 273, spesa di ricerca per la 274. Solo fino al 2024."""
import json
import time
import urllib.request

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
BASE = "https://data.sec.gov/api/xbrl/frames/us-gaap/{}/USD/{}.json"


def societa(voce, periodo):
    time.sleep(1.1)
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE.format(voce, periodo), headers=UA), timeout=60) as r:
            return {d["cik"] for d in json.load(r)["data"]}
    except Exception as e:  # 404: la voce non esiste per quel periodo
        print("  manca", voce, periodo, type(e).__name__)
        return set()


for anno in (2015, 2018, 2023):
    anticipi = set()
    for voce in ("DeferredRevenueCurrent", "ContractWithCustomerLiabilityCurrent",
                 "DeferredRevenue", "ContractWithCustomerLiability"):
        anticipi |= societa(voce, f"CY{anno}Q4I")
    ricerca = societa("ResearchAndDevelopmentExpense", f"CY{anno}")
    print(anno, "anticipi dei clienti:", len(anticipi), "| spesa di ricerca:", len(ricerca))
