"""Prova 22: scarica da EDGAR (data.sec.gov) date dei comunicati e bilanci per le azioni dell'universo con CIK.
Lancio: python3 -I stock/ricerca/prova_022/scarica_sec.py   (riprende da dove era arrivato: salta i file gia' salvati)
Regole: intestazione generica, al massimo 2 richieste al secondo, su 403/429 attesa di 60 secondi e fino a 5 tentativi.
Salva per ogni CIK, ridotto ai campi usati e tagliato al 31/12/2024 (nessun documento dopo), in stock/ricerca/dati/p22_sec/."""
from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path

import requests

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
from stock.ricerca import dati_comuni as dc  # noqa: E402

OUT = RADICE / "stock/ricerca/dati/p22_sec"
UA = {"User-Agent": "ricerca-azioni/1.0"}
FINE = "2024-12-31"
INIZIO = "2014-01-01"
PAUSA = 0.5
CONCETTI = {"us-gaap": ["EarningsPerShareDiluted", "NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "Assets", "GrossProfit",
                        "PaymentsForRepurchaseOfCommonStock"],
            "dei": ["EntityCommonStockSharesOutstanding"]}
_ultimo = [0.0]
S = requests.Session()
S.headers.update(UA)


def prendi(url: str) -> dict | None:
    for t in range(6):
        att = PAUSA - (time.time() - _ultimo[0])
        if att > 0:
            time.sleep(att)
        _ultimo[0] = time.time()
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


def mappa() -> dict[str, int]:
    t = json.loads((RADICE / "stock/ricerca/dati/sec_company_tickers.json").read_text())
    m: dict[str, int] = {}
    for v in t.values():
        m.setdefault(v["ticker"].upper(), int(v["cik_str"]))
    return m


def simboli_cik() -> dict[str, int]:
    d = dc.giornalieri_universo(500)
    m = mappa()
    out = {}
    for s in sorted(d["simbolo"].unique()):
        c = m.get(s) or m.get(s.replace(".", "-"))
        if c:
            out[s] = c
    return out


def riduci_sub(j: dict) -> list:
    righe = []

    def aggiungi(blocco):
        for i in range(len(blocco["form"])):
            f = blocco["filingDate"][i]
            if INIZIO <= f <= FINE and blocco["form"][i] in ("8-K", "8-K/A") and "2.02" in (blocco["items"][i] or "").split(","):
                righe.append([blocco["form"][i], blocco["items"][i], f, blocco["acceptanceDateTime"][i], blocco["accessionNumber"][i]])
    aggiungi(j["filings"]["recent"])
    for p in j["filings"].get("files", []):
        if p.get("filingTo", "9999") >= INIZIO and p.get("filingFrom", "0000") <= FINE:
            aggiungi(prendi("https://data.sec.gov/submissions/" + p["name"]))
    return righe


def riduci_fatti(j: dict) -> list:
    righe = {}
    for ns, lista in CONCETTI.items():
        for c in lista:
            for unita, voci in j.get("facts", {}).get(ns, {}).get(c, {}).get("units", {}).items():
                for v in voci:
                    if v.get("form") not in ("10-K", "10-Q") or v["filed"] > FINE:
                        continue
                    k = (c, v.get("start", ""), v["end"])
                    if k not in righe or v["filed"] < righe[k][4]:
                        righe[k] = [c, v.get("start", ""), v["end"], v["val"], v["filed"], v["form"], unita]
    return list(righe.values())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sc = simboli_cik()
    ciks = sorted(set(sc.values()))
    (OUT / "simboli_cik.json").write_text(json.dumps(sc))
    print(len(sc), "simboli con CIK,", len(ciks), "CIK diversi", flush=True)
    for n, c in enumerate(ciks):
        fs, ff = OUT / f"sub_{c:010d}.json.gz", OUT / f"fatti_{c:010d}.json.gz"
        if not fs.exists():
            j = prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
            r = riduci_sub(j) if j else []
            with gzip.open(fs, "wt") as f:
                json.dump(r, f)
        if not ff.exists():
            j = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
            r = riduci_fatti(j) if j else []
            with gzip.open(ff, "wt") as f:
                json.dump(r, f)
        if n % 50 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", flush=True)


if __name__ == "__main__":
    main()
