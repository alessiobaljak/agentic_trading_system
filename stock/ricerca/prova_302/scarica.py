"""Prova 302: moduli 8-K delle società che `dati/p184/depositi.parquet` non ha. SEC: una richiesta ogni 2 secondi. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_302.scarica"""
import time
from pathlib import Path
import pandas as pd, requests

C = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p302")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
ULTIMA = [0.0]


def chiedi(nome):
    for k in range(5):
        time.sleep(max(0.0, 2.0 - (time.time() - ULTIMA[0]))); ULTIMA[0] = time.time()
        r = requests.get("https://data.sec.gov/submissions/" + nome, headers=UA, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        time.sleep(20 * (k + 1))
    r.raise_for_status()


def main():
    R, assenti = [], []
    ciks = pd.read_csv(C / "cik_mancanti.csv").cik
    for n, cik in enumerate(ciks):
        j = chiedi(f"CIK{cik:010d}.json")
        if j is None:
            assenti.append(cik); continue
        blocchi = [j["filings"]["recent"]]
        for f in j["filings"].get("files", []):
            if f.get("filingTo", "9999") >= "2015-11-01" and f.get("filingFrom", "0") <= "2025-01-02":
                blocchi.append(chiedi(f["name"]))
        for b in blocchi:
            for acc, form, items, t in zip(b["accessionNumber"], b["form"], b["items"], b["acceptanceDateTime"]):
                if form == "8-K" and "2.02" in (items or "") and "2015-11-01" <= t[:10] <= "2025-01-01":
                    R.append((cik, form, items, acc, t[:19]))
        if n % 40 == 0:
            print(n, len(ciks), len(R), flush=True)
    d = pd.DataFrame(R, columns=["cik", "form", "items", "acc", "utc"]); d["utc"] = pd.to_datetime(d.utc)
    d = d[d.utc < "2025-01-01 05:00:00"]
    d.to_parquet(C / "depositi_nuovi.parquet", index=False)
    print("chieste", len(ciks), "assenti", len(assenti), "con comunicati", d.cik.nunique(), "comunicati", len(d))


if __name__ == "__main__":
    main()
