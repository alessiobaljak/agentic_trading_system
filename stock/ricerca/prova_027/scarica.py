"""Prova 27: scarica da data.sec.gov i moduli usati (8-K con tutte le voci, NT 10-K, NT 10-Q, SC 13D e /A) per i CIK dell'universo della prova 22.
Lancio: python3 -I stock/ricerca/prova_027/scarica.py  (riprende: salta i file gia' salvati). Intestazione generica, al massimo 2 richieste al secondo,
su 403/429 attesa di 60 secondi e fino a 5 tentativi. Taglio al 31/12/2024: nessun documento dopo. Salva in stock/ricerca/dati/p27_sec/."""
from __future__ import annotations

import gzip
import json
import time
from pathlib import Path

import requests

RADICE = Path(__file__).resolve().parents[3]
OUT = RADICE / "stock/ricerca/dati/p27_sec"
SRC = RADICE / "stock/ricerca/dati/p22_sec"
UA = {"User-Agent": "ricerca-azioni/1.0"}
FINE, INIZIO = "2024-12-31", "2014-01-01"
PAUSA = 0.5
FORME = ("8-K", "NT 10-K", "NT 10-Q", "SC 13D", "SC 13D/A")
_u = [0.0]
S = requests.Session()
S.headers.update(UA)


def prendi(url):
    for t in range(5):
        a = PAUSA - (time.time() - _u[0])
        if a > 0:
            time.sleep(a)
        _u[0] = time.time()
        try:
            r = S.get(url, timeout=90)
        except requests.RequestException as e:
            print("errore rete", url, e, flush=True)
            time.sleep(60)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code in (403, 429):
            print(f"{r.status_code} su {url}: attendo 60 secondi (tentativo {t + 1})", flush=True)
            time.sleep(60)
            continue
        print("stato", r.status_code, url, flush=True)
        time.sleep(10)
    raise RuntimeError("troppi tentativi: " + url)


def riduci(j):
    righe = []

    def agg(b):
        for i in range(len(b["form"])):
            f = b["filingDate"][i]
            if INIZIO <= f <= FINE and b["form"][i] in FORME:
                righe.append([b["form"][i], b["items"][i] or "", f, b["acceptanceDateTime"][i], b["accessionNumber"][i]])
    agg(j["filings"]["recent"])
    for p in j["filings"].get("files", []):
        if p.get("filingTo", "9999") >= INIZIO and p.get("filingFrom", "0000") <= FINE:
            agg(prendi("https://data.sec.gov/submissions/" + p["name"]))
    return righe


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ciks = sorted(int(p.name[4:14]) for p in SRC.glob("sub_*.json.gz"))
    print(len(ciks), "CIK", flush=True)
    nonrisolti = []
    for n, c in enumerate(ciks):
        fs = OUT / f"sub_{c:010d}.json.gz"
        if fs.exists():
            continue
        try:
            j = prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
            r = riduci(j) if j else []
        except RuntimeError as e:
            nonrisolti.append(c)
            print("NON RISOLTO", c, e, flush=True)
            continue
        with gzip.open(fs, "wt") as f:
            json.dump(r, f)
        if n % 50 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    (OUT / "non_risolti.json").write_text(json.dumps(nonrisolti))
    print("FINITO, non risolti:", len(nonrisolti), flush=True)


if __name__ == "__main__":
    main()
