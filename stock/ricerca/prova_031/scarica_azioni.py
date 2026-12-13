"""Prova 31: scarica da data.sec.gov le azioni in circolazione con tutte le classi (REGOLE.md, correzione). Riprende da dove era arrivato.
Regole: intestazione generica, al massimo 2 richieste al secondo, su 403/429 attesa di 60 secondi. Salva in dati/p31_sec/ le voci
(concetto, fine, valore, deposito, modulo, accn) di 10-K e 10-Q fino al 31/12/2024. Lancio: python3 -I stock/ricerca/prova_031/scarica_azioni.py"""
import gzip, json, sys, time
from pathlib import Path
import requests

RADICE = Path(__file__).resolve().parents[3]
OUT = RADICE / "stock/ricerca/dati/p31_sec"
SC = RADICE / "stock/ricerca/dati/p22_sec/simboli_cik.json"
CONC = {"dei": ["EntityCommonStockSharesOutstanding"], "us-gaap": ["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]}
S = requests.Session(); S.headers.update({"User-Agent": "ricerca-azioni/1.0"})
ultimo = [0.0]

def prendi(url):
    for t in range(6):
        a = 0.5 - (time.time() - ultimo[0])
        if a > 0: time.sleep(a)
        ultimo[0] = time.time()
        try: r = S.get(url, timeout=90)
        except requests.RequestException as e:
            print("rete", e, flush=True); time.sleep(60); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 404: return None
        if r.status_code in (403, 429):
            print(r.status_code, "attendo 60 s", flush=True); time.sleep(60); continue
        time.sleep(10)
    raise RuntimeError(url)

def riduci(j):
    out = []
    for ns, lista in CONC.items():
        for c in lista:
            for u, voci in j.get("facts", {}).get(ns, {}).get(c, {}).get("units", {}).items():
                for v in voci:
                    if v.get("form") in ("10-K", "10-Q") and v["filed"] <= "2024-12-31":
                        out.append([c, v["end"], v["val"], v["filed"], v["form"], v.get("accn", ""), v.get("start", "")])
    return out

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ciks = sorted(set(json.loads(SC.read_text()).values()))
    for n, c in enumerate(ciks):
        f = OUT / f"azioni_{c:010d}.json.gz"
        if f.exists(): continue
        j = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
        with gzip.open(f, "wt") as fh: json.dump(riduci(j) if j else [], fh)
        if n % 100 == 0: print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", flush=True)
