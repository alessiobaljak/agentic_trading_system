"""Prova 149: scarico dei dati dalla SEC (solo lettura). Passi (lanciare in ordine, dalla radice):
  python3 -B -m stock.ricerca.prova_149.scarica sub     # indice dei moduli (Financial Statement Data Sets 2015-2024), solo sub.txt
  python3 -B -m stock.ricerca.prova_149.scarica fatti   # companyfacts delle società con codice di settore 2834/2835/2836/8731
Niente con data di deposito dopo il 31/12/2024 viene salvato. Intestazione generica, al massimo 4 richieste al secondo."""
import gzip
import io
import json
import sys
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

DATI = Path(__file__).resolve().parent / "dati"
SETTORI = {"2834", "2835", "2836", "8731"}
FINE = "2024-12-31"
S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})
_ultimo = [0.0]
TAG = ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash",
       "CashCashEquivalentsAndShortTermInvestments", "ShortTermInvestments", "MarketableSecuritiesCurrent",
       "AvailableForSaleSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent",
       "HeldToMaturitySecuritiesCurrent", "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent", "Liabilities", "Assets",
       "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "LiabilitiesAndStockholdersEquity",
       "LiabilitiesCurrent", "LiabilitiesNoncurrent", "CommonStockSharesOutstanding"]


def prendi(url):
    for t in range(60):
        att = 0.6 - (time.time() - _ultimo[0])
        if att > 0:
            time.sleep(att)
        _ultimo[0] = time.time()
        try:
            r = S.get(url, timeout=180)
        except requests.RequestException as e:
            print("rete", url, type(e).__name__, flush=True)
            time.sleep(30)
            continue
        if r.status_code in (200, 404):
            return r
        print(r.status_code, url, "attendo", flush=True)
        time.sleep(120 if r.status_code in (403, 429) else 20)
    raise RuntimeError("troppi tentativi " + url)


def sub():
    (DATI / "sub").mkdir(parents=True, exist_ok=True)
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = DATI / "sub" / f"{a}q{q}.csv.gz"
            if f.exists():
                continue
            r = prendi(f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{a}q{q}.zip")
            if r.status_code != 200:
                print("manca", a, q, r.status_code, flush=True)
                continue
            z = zipfile.ZipFile(io.BytesIO(r.content))
            d = pd.read_csv(z.open("sub.txt"), sep="\t", dtype=str, keep_default_na=False, encoding="utf-8", encoding_errors="replace")
            d = d[d["filed"] <= FINE.replace("-", "")]
            col = [c for c in ("adsh", "cik", "name", "sic", "former", "changed", "form", "period", "filed", "accepted", "fye", "instance", "countryinc") if c in d]
            d[col].to_csv(f, index=False)
            print(a, q, len(d), flush=True)


def indice() -> pd.DataFrame:
    return pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted((DATI / "sub").glob("*.csv.gz"))], ignore_index=True)


def fatti():
    (DATI / "fatti").mkdir(parents=True, exist_ok=True)
    d = indice()
    ciks = sorted(d.loc[d["sic"].isin(SETTORI), "cik"].astype(int).unique())
    print("società:", len(ciks), flush=True)
    for i, c in enumerate(ciks):
        f = DATI / "fatti" / f"{c}.json.gz"
        if f.exists():
            continue
        r = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
        out = {"cik": int(c),"nome": "", "usgaap": {}, "dei": {}, "altre": []}
        if r.status_code == 200:
            j = r.json()
            out["nome"] = j.get("entityName", "")
            fa = j.get("facts", {})
            out["altre"] = [k for k in fa if k not in ("us-gaap", "dei")]
            for tag in TAG:
                v = fa.get("us-gaap", {}).get(tag, {}).get("units", {}).get("USD" if tag != "CommonStockSharesOutstanding" else "shares", [])
                v = [x for x in v if x.get("filed", "9999") <= FINE]
                if v:
                    out["usgaap"][tag] = v
            for tag, unita in (("EntityCommonStockSharesOutstanding", "shares"), ("EntityPublicFloat", "USD")):
                v = fa.get("dei", {}).get(tag, {}).get("units", {}).get(unita, [])
                v = [x for x in v if x.get("filed", "9999") <= FINE]
                if v:
                    out["dei"][tag] = v
        else:
            out["stato"] = r.status_code
        with gzip.open(f, "wt") as h:
            json.dump(out, h)
        if i % 200 == 0:
            print(i, flush=True)
    print("FINITO", flush=True)


if __name__ == "__main__":
    {"sub": sub, "fatti": fatti}[sys.argv[1]]()
