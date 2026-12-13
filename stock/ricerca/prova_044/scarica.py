"""Prova 44: scarica da data.sec.gov (intestazione generica, 4 richieste al secondo al massimo) i moduli 10-12B e le azioni dichiarate.
Lancio dalla radice: python3 -I stock/ricerca/prova_044/scarica.py   (riprende: salta i file gia' salvati; niente dopo il 31/12/2024).
Salva in stock/ricerca/dati/p44_sec/: sub_<CIK>.json.gz (solo 10-12B e 10-12B/A) e facts_<CIK>.json.gz (azioni dichiarate)."""
from __future__ import annotations
import gzip, json, sys, time
from pathlib import Path
import pandas as pd
import requests

RADICE = Path(__file__).resolve().parents[3]
OUT = RADICE / "stock/ricerca/dati/p44_sec"
UA = {"User-Agent": "ricerca-azioni/1.0"}
PAUSA = 0.25
FORME = ("10-12B", "10-12B/A")
FINE = "2024-12-31"
_u = [0.0]
S = requests.Session(); S.headers.update(UA)


def prendi(url):
    for t in range(6):
        a = PAUSA - (time.time() - _u[0])
        if a > 0:
            time.sleep(a)
        _u[0] = time.time()
        try:
            r = S.get(url, timeout=90)
        except requests.RequestException as e:
            print("errore rete", url, e, flush=True); time.sleep(30); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code in (403, 429):
            print(r.status_code, url, "attendo 60 s", flush=True); time.sleep(60); continue
        print("stato", r.status_code, url, flush=True); time.sleep(10)
    raise RuntimeError("troppi tentativi " + url)


def mappa_cik() -> dict[str, int]:
    t = json.loads((RADICE / "stock/ricerca/dati/sec_company_tickers.json").read_text())
    m: dict[str, int] = {}
    for v in t.values():
        m.setdefault(v["ticker"].upper(), int(v["cik_str"]))
    return m


def elenco() -> pd.DataFrame:
    q = pd.read_csv(RADICE / "stock/ricerca/prova_007/risultati/quotazioni_prese.csv", parse_dates=["ora"])
    q = q[q["ora"] <= "2023-12-31"].copy()
    q["cik"] = q["simbolo"].map(mappa_cik())
    return q


def riduci_sub(j):
    righe = []
    def agg(b):
        for i in range(len(b["form"])):
            if b["form"][i] in FORME and b["filingDate"][i] <= FINE:
                righe.append([b["form"][i], b["filingDate"][i], b["accessionNumber"][i]])
    agg(j["filings"]["recent"])
    for p in j["filings"].get("files", []):
        agg(prendi("https://data.sec.gov/submissions/" + p["name"]))
    return righe


def riduci_facts(j):
    try:
        u = j["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]
    except KeyError:
        return []
    return [[x["val"], x["filed"], x["end"]] for x in u if x["filed"] <= FINE]


def salva(f, o):
    with gzip.open(f, "wt") as h:
        json.dump(o, h)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    q = elenco()
    ciks = sorted(set(int(c) for c in q["cik"].dropna()))
    print(len(q), "quotazioni,", len(ciks), "CIK", flush=True)
    for n, c in enumerate(ciks):
        fs = OUT / f"sub_{c:010d}.json.gz"
        if not fs.exists():
            j = prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
            salva(fs, {"nome": j.get("name"), "moduli": riduci_sub(j)} if j else {"nome": None, "moduli": None})
        if n % 100 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    sub = {}
    for c in ciks:
        with gzip.open(OUT / f"sub_{c:010d}.json.gz", "rt") as h:
            sub[c] = json.load(h)
    con = [c for c in ciks if sub[c]["moduli"]]
    print("CIK con almeno un 10-12B:", len(con), flush=True)
    for n, c in enumerate(con):
        ff = OUT / f"facts_{c:010d}.json.gz"
        if ff.exists():
            continue
        j = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
        salva(ff, riduci_facts(j) if j else None)
        if n % 50 == 0:
            print("facts", n, "/", len(con), time.strftime("%H:%M:%S"), flush=True)
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
