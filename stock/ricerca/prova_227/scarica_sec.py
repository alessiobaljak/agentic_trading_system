"""Prova 227: azioni in circolazione (companyfacts, per chi non è già in dati/p22_sec) e 8-K con la voce 2.01 (fusioni, acquisti, scorpori conclusi).
Una richiesta ogni 2,2 secondi, niente dopo il 31/12/2024. Riprende da dove era arrivato.   python3 -m stock.ricerca.prova_227.scarica_sec"""
from __future__ import annotations

import gzip
import json
import time

import pandas as pd
import requests

from stock.ricerca.prova_227 import comune as C

FINE, DA, PAUSA = "2024-12-31", "2015-10-01", 2.2
S = requests.Session(); S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})
_ultimo = [0.0]


def prendi(url):
    for t in range(6):
        time.sleep(max(0, PAUSA - (time.time() - _ultimo[0]))); _ultimo[0] = time.time()
        try:
            r = S.get(url, timeout=90)
        except requests.RequestException:
            time.sleep(30); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        print("stato", r.status_code, url, flush=True); time.sleep(60)
    raise RuntimeError("troppi tentativi: " + url)


def salva(f, x):
    with gzip.open(f.with_suffix(".parziale"), "wt") as h:
        json.dump(x, h)
    f.with_suffix(".parziale").rename(f)


def fatti(c):
    f = C.D / "sec" / f"fatti_{c:010d}.json.gz"
    if f.exists() or (C.DATI / "p22_sec" / f.name).exists():
        return
    j = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json") or {}
    righe = {}
    for unita, voci in j.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).items():
        for v in voci:
            if v.get("form") in ("10-K", "10-Q") and v["filed"] <= FINE:
                k = v["end"]
                if k not in righe or v["filed"] < righe[k][4]:
                    righe[k] = ["EntityCommonStockSharesOutstanding", "", v["end"], v["val"], v["filed"], v["form"], unita]
    salva(f, {"nome": j.get("entityName", ""), "righe": list(righe.values())})


def otto_k(c):
    f = C.D / "sec" / f"k_{c:010d}.json.gz"
    if f.exists():
        return
    j = prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
    date = []

    def aggiungi(b):
        for i in range(len(b["form"])):
            d = b["filingDate"][i]
            if DA <= d <= FINE and b["form"][i] in ("8-K", "8-K12B") and "2.01" in (b["items"][i] or "").split(","):
                date.append(d)
    if j:
        aggiungi(j["filings"]["recent"])
        for p in j["filings"].get("files", []):
            if p.get("filingTo", "9999") >= DA and p.get("filingFrom", "0000") <= FINE:
                b = prendi("https://data.sec.gov/submissions/" + p["name"])
                if b:
                    aggiungi(b)
    salva(f, {"nome": (j or {}).get("name", ""), "date": sorted(date)})


if __name__ == "__main__":
    (C.D / "sec").mkdir(parents=True, exist_ok=True)
    ciks = sorted({int(x) for x in C.tavola().cik.dropna() if x > 0})
    for n, c in enumerate(ciks):
        fatti(c)
    print("fatti finiti", time.strftime("%H:%M:%S"), flush=True)
    for n, c in enumerate(ciks):
        otto_k(c)
        if n % 50 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", time.strftime("%H:%M:%S"), flush=True)
