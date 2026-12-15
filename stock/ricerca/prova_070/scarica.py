"""Prova 70 (e 72): scarico dei moduli della SEC da data.sec.gov (MAI www.sec.gov) e dei prezzi mancanti. RIPRENDE da dove era arrivato.

Lancio (uno alla volta):
    python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_070/scarica.py frames    # 36 richieste: elenco CIK 2015-2023
    python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_070/scarica.py moduli    # un file per societa' (circa 1 ora)
    python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_070/scarica.py prezzi    # prezzi Alpaca raw e all dei simboli mancanti (dopo prova.py --simboli)

Regole: User-Agent «ricerca-azioni/1.0», al massimo 3 richieste al secondo in totale, su 403/429/5xx attesa e nuovi tentativi, solo host data.sec.gov.
Cosa resta in dati/p70_sec/ (riutilizzabile dalla prova 72; formato in dati/p70_sec/LEGGIMI.md):
    frames/CY<anno>Q<q>I.csv.gz            cik, nome  (una riga per societa' che ha riportato Assets in quel trimestre)
    ciks.csv                               unione dei CIK, con l'elenco dei trimestri
    moduli/<cik a 10 cifre>.json.gz        {cik, nome, tickers_oggi, moduli:[[modulo, deposito, accettazione, items, documento_principale], ...]}
                                           solo i moduli della lista MODULI, con accettazione fino al 31/12/2024 (periodo chiuso: stock/VAULT.md)
    mancanti_404.csv                       CIK senza file submissions (404)
Se il blocco `recent` non arriva al 1/1/2016 si leggono anche i file di `filings.files` che toccano il periodo dal 1/1/2015 (VERIFICA.md).
"""
from __future__ import annotations

import gzip
import io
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
OUT = RADICE / "stock/ricerca/dati/p70_sec"
FINE = pd.Timestamp("2024-12-31 23:59:59")
UA = {"User-Agent": "ricerca-azioni/1.0"}
HOST = "https://data.sec.gov/"
PAUSA = 1 / 3.0
MODULI = {"SC14D9C", "SC 14D9", "PREM14A", "DEFM14A", "25-NSE", "15-12B", "15-12G", "10-K", "10-Q", "10-12B", "10-12B/A", "S-1", "S-1/A", "424B1", "424B4"}
# i moduli dopo i primi nove servono alla prova 72 (scorpori: 10-12B, S-1, 424B*); la 70 usa solo i primi nove
INIZIO_FILE = "2015-01-01"
_blocco = threading.Lock()
_ultimo = [0.0]


def _attesa() -> None:
    with _blocco:
        a = PAUSA - (time.time() - _ultimo[0])
        if a > 0:
            time.sleep(a)
        _ultimo[0] = time.time()


def prendi(url: str, S: requests.Session):
    assert url.startswith(HOST), url          # mai www.sec.gov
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


def sessione() -> requests.Session:
    S = requests.Session(); S.headers.update(UA); return S


# ------------------------------------------------------------------ 1. frames
def frames() -> None:
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    S = sessione()
    for a in range(2015, 2024):
        for q in (1, 2, 3, 4):
            nome = f"CY{a}Q{q}I"
            f = OUT / "frames" / f"{nome}.csv.gz"
            if f.exists():
                continue
            j = prendi(f"{HOST}api/xbrl/frames/us-gaap/Assets/USD/{nome}.json", S)
            if j == "404":
                print("frame mancante", nome); continue
            pd.DataFrame([{"cik": int(x["cik"]), "nome": x.get("entityName", "")} for x in j["data"]]).drop_duplicates("cik").to_csv(f, index=False)
            print(nome, len(j["data"]), flush=True)
    righe = {}
    for f in sorted((OUT / "frames").glob("CY*.csv.gz")):
        for c, n in pd.read_csv(f, dtype={"nome": str}, keep_default_na=False).itertuples(index=False):
            righe.setdefault(c, {"nome": n, "trimestri": []})["trimestri"].append(f.name[2:8])
    pd.DataFrame([{"cik": c, "nome": v["nome"], "trimestri": ";".join(v["trimestri"])} for c, v in sorted(righe.items())]).to_csv(OUT / "ciks.csv", index=False)
    print("CIK totali", len(righe))


# ------------------------------------------------------------------ 2. moduli
def _righe(blocco: dict) -> list:
    out = []
    n = len(blocco.get("form", []))
    for i in range(n):
        f = blocco["form"][i]
        if f not in MODULI:
            continue
        acc = blocco["acceptanceDateTime"][i]
        if pd.Timestamp(acc[:19]) > FINE or blocco["filingDate"][i] > "2024-12-31":
            continue
        out.append([f, blocco["filingDate"][i], acc, blocco["items"][i] if blocco.get("items") else "", blocco["primaryDocument"][i]])
    return out


_loc = threading.local()


def _sess():
    if not hasattr(_loc, "S"):
        _loc.S = sessione()
    return _loc.S


def uno(cik: int):
    f = OUT / "moduli" / f"{cik:010d}.json.gz"
    if f.exists():
        return cik, "gia"
    S = _sess()
    j = prendi(f"{HOST}submissions/CIK{cik:010d}.json", S)
    if j == "404":
        return cik, "404"
    rec = j["filings"]["recent"]
    moduli = _righe(rec)
    prima = min(rec["filingDate"]) if rec.get("filingDate") else "9999"
    extra = 0
    if prima > "2016-01-01":
        for fl in j["filings"].get("files", []):
            if fl.get("filingTo", "0000") >= INIZIO_FILE:
                k = prendi(f"{HOST}submissions/{fl['name']}", S)
                if k != "404":
                    moduli += _righe(k); extra += 1
    moduli = sorted({tuple(m) for m in moduli}, key=lambda m: (m[2], m[0]))
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as g:
        json.dump({"cik": cik, "nome": j.get("name", ""), "tickers_oggi": j.get("tickers", []), "file_extra_letti": extra, "moduli": [list(m) for m in moduli]}, g)
    tmp.rename(f)
    return cik, "ok"


def moduli() -> None:
    (OUT / "moduli").mkdir(parents=True, exist_ok=True)
    ciks = pd.read_csv(OUT / "ciks.csv")["cik"].tolist()
    m404 = set(pd.read_csv(OUT / "mancanti_404.csv")["cik"]) if (OUT / "mancanti_404.csv").exists() else set()
    serve = [c for c in ciks if c not in m404 and not (OUT / "moduli" / f"{c:010d}.json.gz").exists()]
    print("da scaricare", len(serve), "di", len(ciks), flush=True)
    nuovi404 = []
    with ThreadPoolExecutor(10) as ex:
        for k, (c, s) in enumerate(ex.map(uno, serve)):
            if s == "404":
                nuovi404.append(c)
            if k % 200 == 0:
                print(k, "/", len(serve), time.strftime("%H:%M:%S"), flush=True)
    if nuovi404:
        pd.DataFrame({"cik": sorted(m404 | set(nuovi404))}).to_csv(OUT / "mancanti_404.csv", index=False)
    print("FINITO moduli; 404:", len(nuovi404))


# ------------------------------------------------------------------ 3. prezzi mancanti
def prezzi() -> None:
    from stock.ricerca import dati_comuni as dc
    serve = pd.read_csv(OUT / "simboli_da_scaricare.csv", dtype=str, keep_default_na=False)["simbolo"].tolist()
    senza, errori = [], []
    def due(s):
        for t in range(4):
            try:
                a = dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "all")
                r = dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "raw")
                return s, (len(a) > 0 and len(r) > 0)
            except Exception as e:  # noqa: BLE001
                print("errore", s, str(e)[:100], flush=True); time.sleep(10)
        return s, None
    with ThreadPoolExecutor(3) as ex:
        for k, (s, ok) in enumerate(ex.map(due, serve)):
            if ok is None: errori.append(s)
            elif not ok: senza.append(s)
            if k % 100 == 0:
                print(k, "/", len(serve), time.strftime("%H:%M:%S"), flush=True)
    pd.DataFrame({"simbolo": senza}).to_csv(OUT / "prezzi_senza_barre.csv", index=False)
    pd.DataFrame({"simbolo": errori}).to_csv(OUT / "prezzi_errori.csv", index=False)
    print("FINITO prezzi; senza barre", len(senza), "errori", len(errori))


if __name__ == "__main__":
    {"frames": frames, "moduli": moduli, "prezzi": prezzi}[sys.argv[1]]()
