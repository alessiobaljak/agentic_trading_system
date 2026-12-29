"""Depositi 8-K, 10-K, 10-Q (2014-06 - 2024) delle societa' dei candidati, da data.sec.gov. Al massimo 2 richieste al secondo."""
import time
import pandas as pd, requests
from stock.ricerca.prova_215.comune import *
from stock.ricerca.legame import legame, attacca

C = (D / "candidati.txt").read_text().split()
mesi = pd.date_range("2016-01-01", "2024-12-01", freq="MS")
t = pd.DataFrame([(g, s) for g in mesi for s in C], columns=["g", "sim"])
t = attacca(t, legame()); t.dropna(subset=["cik"]).to_parquet(D / "legame_mesi.parquet")
ciks = sorted({int(c) for c in t.cik.dropna()})
print("candidati", len(C), "con societa' in almeno un mese", t.dropna(subset=["cik"]).sim.nunique(), "societa'", len(ciks), flush=True)
S = requests.Session(); S.headers.update(UA); ultimo = [0.0]


def prendi(url):
    for i in range(6):
        time.sleep(max(0, 0.55 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = S.get(url, timeout=90)
        except requests.RequestException: time.sleep(30); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 404: return None
        time.sleep(60 if r.status_code in (403, 429) else 10)
    raise RuntimeError("SEC: troppi tentativi " + url)


def righe(cik, b):
    for f, it, a in zip(b["form"], b["items"], b["acceptanceDateTime"]):
        if f in ("8-K", "10-K", "10-Q", "10-KT", "10-QT") and "2014-06-01" <= a[:10] <= "2024-12-31": yield cik, f, "2.02" in (it or "").split(","), a[:19]


R_, vuoti = [], []
for n, c in enumerate(ciks):
    j = prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
    if j is None: vuoti.append(c); continue
    x = list(righe(c, j["filings"]["recent"]))
    for p in j["filings"].get("files", []):
        if p.get("filingTo", "9999") >= "2014-06-01" and p.get("filingFrom", "0000") <= "2024-12-31":
            y = prendi("https://data.sec.gov/submissions/" + p["name"])
            if y: x += list(righe(c, y))
    R_ += x
    if n % 200 == 0: print(n, len(ciks), len(R_), flush=True)
d = pd.DataFrame(R_, columns=["cik", "form", "v202", "utc"]).drop_duplicates(); d.to_parquet(D / "depositi.parquet")
print("righe", len(d), "societa' senza risposta", len(vuoti), "8-K 2.02", int(((d.form == "8-K") & d.v202).sum()))
