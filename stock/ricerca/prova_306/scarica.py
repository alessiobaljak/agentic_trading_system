"""Prova 306: voci dei prestiti (e segni di fusione) da companyfacts della SEC per le banche dell'universo. Una richiesta ogni 2 secondi. Riprende da dove era.
Scrive ricerca/dati/p306/fatti/<cik>.parquet (solo depositi prima del 1/1/2025). Uso: python3 -m stock.ricerca.prova_306.scarica"""
import time
from pathlib import Path
import pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_306")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p306/fatti")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
VOCI = ["LoansAndLeasesReceivableNetReportedAmount", "LoansAndLeasesReceivableNetOfDeferredIncome",
        "FinancingReceivableExcludingAccruedInterestAfterAllowanceForCreditLoss", "FinancingReceivableAfterAllowanceForCreditLoss", "NotesReceivableNet"]
FUSIONI = ["BusinessCombinationConsiderationTransferred1", "BusinessAcquisitionCostOfAcquiredEntityPurchasePrice", "PaymentsToAcquireBusinessesNetOfCashAcquired",
           "CashAcquiredFromAcquisition", "BusinessCombinationRecognizedIdentifiableAssetsAcquiredAndLiabilitiesAssumedLiabilitiesDeposits", "BusinessAcquisitionEquityInterestsIssuedOrIssuableValueAssigned"]
COL = ["cik", "tag", "start", "end", "val", "accn", "form", "filed"]

if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    cik = sorted(pd.read_csv(QUI / "conteggio_banche.csv").cik.unique())
    errori = []
    for i, c in enumerate(cik):
        f = D / f"{c}.parquet"
        if f.exists():
            continue
        for k in range(5):
            time.sleep(2)
            try:
                r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(c):010d}.json", headers=UA, timeout=120)
            except requests.RequestException:
                time.sleep(10); continue
            if r.status_code in (200, 404):
                break
            time.sleep(20 * (k + 1))
        if r.status_code != 200:
            errori.append((int(c), r.status_code)); continue
        g = r.json().get("facts", {}).get("us-gaap", {})
        R = [(int(c), t, x.get("start"), x["end"], x["val"], x["accn"], x["form"], x["filed"])
             for t in VOCI + FUSIONI for x in g.get(t, {}).get("units", {}).get("USD", []) if x["filed"] < "2025-01-01"]
        pd.DataFrame(R, columns=COL).to_parquet(D / f"{c}.parziale", index=False); (D / f"{c}.parziale").rename(f)
        if i % 30 == 0:
            print(i, "di", len(cik), flush=True)
    print("fatti", len(list(D.glob("*.parquet"))), "di", len(cik), "errori", errori)
