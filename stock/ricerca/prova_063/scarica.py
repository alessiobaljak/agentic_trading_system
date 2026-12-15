"""Prova 63: scarica da EDGAR (data.sec.gov, mai www.sec.gov) i fatti annuali delle societa' dell'universo con prezzi.
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_063/scarica.py   (riprende da dove era arrivato)
Regole: User-Agent «ricerca-azioni/1.0», al massimo 3 richieste al secondo in totale, su 403/429/5xx attesa e fino a 6 tentativi.
Per ogni CIK salva (ridotto, tagliato al 31/12/2024 sulla data di deposito) in dati/p63_sec/fatti_<cik>.json.gz:
  annuali: InterestExpense, OperatingIncomeLoss, NetCashProvidedByUsedInOperatingActivities (modulo 10-K, USD)
  azioni: dei/EntityCommonStockSharesOutstanding (10-K e 10-Q)
  eta: per ogni data di deposito, il periodo piu' antico fra tutti i fatti depositati fino a quel giorno
Elenco dei mancanti (nessun CIK o 404) in risultati/senza_cik.csv e risultati/mancanti_404.csv."""
from __future__ import annotations

import gzip
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
DATI = RADICE / "stock/ricerca/dati"
OUT = DATI / "p63_sec"
RIS = RADICE / "stock/ricerca/prova_063/risultati"
FINE = "2024-12-31"
UA = {"User-Agent": "ricerca-azioni/1.0"}
PAUSA = 1 / 3.0
_blocco = threading.Lock()
_ultimo = [0.0]
CONC = {"us-gaap": ["InterestExpense", "OperatingIncomeLoss", "NetCashProvidedByUsedInOperatingActivities"]}


def _attesa() -> None:
    with _blocco:
        a = PAUSA - (time.time() - _ultimo[0])
        if a > 0:
            time.sleep(a)
        _ultimo[0] = time.time()


def prendi(url: str, S: requests.Session):
    for t in range(12):
        _attesa()
        try:
            r = S.get(url, timeout=120)
        except requests.RequestException as e:
            print("errore rete", url, str(e)[:80], flush=True)
            time.sleep(20)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return "404"
        print("stato", r.status_code, url, "attendo", flush=True)
        time.sleep(150 if r.status_code in (403, 429) else 15)
    raise RuntimeError("troppi tentativi: " + url)


def riduci(j: dict) -> dict:
    ann, eta = [], {}
    for ns, lista in j.get("facts", {}).items():
        for c, blocco in lista.items():
            for unita, voci in blocco.get("units", {}).items():
                for v in voci:
                    f = v.get("filed", "9999")
                    if f > FINE:
                        continue
                    p = v.get("start") or v.get("end")
                    if p and (f not in eta or p < eta[f]):
                        eta[f] = p
                    if ns == "us-gaap" and c in CONC["us-gaap"] and v.get("form") == "10-K" and unita == "USD":
                        ann.append([c, v.get("start", ""), v["end"], v["val"], f])
    az = []
    for v in j.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", []):
        if v.get("filed", "9999") <= FINE and v.get("form") in ("10-K", "10-Q"):
            az.append([v["end"], v["val"], v["filed"], v["form"]])
    return {"annuali": ann, "azioni": az, "eta": sorted([f, p] for f, p in eta.items())}


def mappa_cik() -> tuple[dict, list]:
    t = json.loads((DATI / "sec_company_tickers.json").read_text())
    tk = {}
    for v in t.values():
        tk.setdefault(v["ticker"].upper(), int(v["cik_str"]))
    kw = dict(usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)
    simboli = sorted(set(pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", **kw)["simbolo"])
                     | set(pd.read_csv(DATI / "p21_giornalieri_nuove.csv.gz", **kw)["simbolo"]))
    m, senza = {}, []
    for s in simboli:
        c = tk.get(s) or tk.get(s.replace(".", "-"))
        if c:
            m[s] = c
        else:
            senza.append(s)
    return m, senza


def un_cik(c: int):
    f = OUT / f"fatti_{c:010d}.json.gz"
    if f.exists():
        return c, "gia"
    S = requests.Session(); S.headers.update(UA)
    j = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json", S)
    if j == "404":
        with gzip.open(f, "wt") as g:
            json.dump({"annuali": [], "azioni": [], "eta": [], "404": True}, g)
        return c, "404"
    with gzip.open(f, "wt") as g:
        json.dump(riduci(j), g)
    return c, "ok"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True); RIS.mkdir(parents=True, exist_ok=True)
    m, senza = mappa_cik()
    (OUT / "simboli_cik.json").write_text(json.dumps(m))
    pd.DataFrame({"simbolo": senza}).to_csv(RIS / "senza_cik.csv", index=False)
    ciks = sorted(set(m.values()))
    print(len(m), "simboli con CIK,", len(ciks), "CIK, senza CIK:", len(senza), flush=True)
    n404, fatti = [], 0
    with ThreadPoolExecutor(3) as ex:
        for c, st in ex.map(un_cik, ciks):
            fatti += 1
            if st == "404":
                n404.append(c)
            if fatti % 200 == 0:
                print(fatti, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    pd.DataFrame({"cik": n404}).to_csv(RIS / "mancanti_404.csv", index=False)
    print("FINITO; 404:", len(n404), flush=True)


if __name__ == "__main__":
    main()
